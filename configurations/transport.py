"""Bound the number of sockets independently from HTTP handler admission.

Use BoundedHTTPProtocol with the configured socket budget in Uvicorn.

Class:
    BurstServer: Drain high-capacity macOS listeners independently of HTTP processing.
    BoundedHTTPProtocol: Protect existing connections as new clients arrive.

Method:
    server_for(config) (uvicorn.Server): Select a single worker for the configured listener.
    listener_options(sockets) (dict): Select the event loop and pending connection backlog.
    serve(app, host, port, root_path) (None): Start a single application worker.

Var:
    None.

Example:
    >>> from configurations.transport import BoundedHTTPProtocol
    >>> callable(BoundedHTTPProtocol)
    True
"""

import asyncio
import errno
import selectors
import sys
import threading
import time
import uvicorn

from fastapi import FastAPI
from uvicorn.protocols.http.h11_impl import H11Protocol

from utilities.metrics import increment


class BoundedHTTPProtocol(H11Protocol):
    """Enforce the configured socket count at connection time.

    Attributes:
        retry_timer (asyncio.TimerHandle | None): Resume time for a throttled connection.
        header_deadline (asyncio.TimerHandle | None): Pending deadline for initial headers.

    Methods:
        connection_made(transport) (None): Accept or close a newly arrived client.
        data_received(data) (None): Bound partial headers on persistent connections.
        on_response_complete() (None): Pause rapid retries on rejected connections.
        connection_lost(exc) (None): Cancel outstanding timers and remove the socket.

    Example:
        >>> from configurations.transport import BoundedHTTPProtocol
        >>> callable(BoundedHTTPProtocol.connection_made)
        True
    """

    accepted_at: float | None = None
    admission: threading.BoundedSemaphore | None = None
    header_deadline: asyncio.TimerHandle | None = None
    retry_timer: asyncio.TimerHandle | None = None

    def connection_made(self, transport: asyncio.Transport) -> None:
        """Accept or close a newly arrived client.

        Args:
            transport (asyncio.Transport): The accepted connection.

        Returns:
            None.

        Raises:
            None.
        """
        super().connection_made(transport)
        # Uvicorn's built-in check rejects *every* request at the socket ceiling,
        # including the ones using connections already admitted. Enforce it once.
        capacity, self.limit_concurrency = self.limit_concurrency, None
        if capacity is not None and len(self.connections) > capacity:
            increment("connection_rejections")
            transport.close()
            return
        # Count the handoff against the initial header deadline.
        elapsed = 0.0 if self.accepted_at is None else time.monotonic() - self.accepted_at
        self.header_deadline = self.loop.call_later(max(0.0, 10 - elapsed), self._expire_headers)

    def data_received(self, data: bytes) -> None:
        """Bound partial headers on persistent connections.

        Args:
            data (bytes): Newly received HTTP bytes.

        Returns:
            None.

        Raises:
            None.
        """
        super().data_received(data)
        if self.cycle is None:
            return
        if self.cycle.response_complete:
            # Uvicorn cancels the idle keep-alive timer on the first byte of
            # the next request. Further fragments must not extend the deadline.
            if self.header_deadline is None:
                self.header_deadline = self.loop.call_later(10, self._expire_headers)
        elif self.header_deadline is not None:
            self.header_deadline.cancel()
            self.header_deadline = None

    def on_response_complete(self) -> None:
        """Pause rapid retries on rejected connections.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        # The rejection has already been sent. Pause this socket only. Resume
        # through Uvicorn so that buffered HTTP pipelines obey the same delay.
        if self.transport.is_closing() or not self.scope["state"].get("pause_retries"):
            super().on_response_complete()
            return
        self.flow.pause_reading()
        self.retry_timer = self.loop.call_later(1, self._resume_requests)

    def _resume_requests(self) -> None:
        """Resume reads and account for the response through Uvicorn.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.retry_timer = None
        super().on_response_complete()

    def _expire_headers(self) -> None:
        """Limit the wait for complete headers without timing out a running handler.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self.scope is None or (self.cycle is not None and self.cycle.response_complete):
            self.transport.close()

    def connection_lost(self, exc: Exception | None) -> None:
        """Cancel outstanding timers and remove the socket.

        Args:
            exc (Exception | None): Transport failure, if one occurred.

        Returns:
            None.

        Raises:
            None.
        """
        if self.header_deadline is not None:
            self.header_deadline.cancel()
        if self.retry_timer is not None:
            self.retry_timer.cancel()
            self.retry_timer = None
            # Uvicorn normally counts the completed response when reads resume.
            self.server_state.total_requests += 1
        if self.admission is not None:
            self.admission.release()
            self.admission = None
        super().connection_lost(exc)


class BurstServer(uvicorn.Server):
    """Keep TCP admission responsive while a single worker serves keep-alive traffic.

    Attributes:
        queue_rejected (int): Clients refused at the shared socket cap.
        handoff_errors (int): Failed transfers to the application loop.
        max_handoff (float): Maximum seconds before attaching a client.

    Methods:
        serve(sockets) (None): Ensure a cancelled worker stops accepting.
        startup(sockets) (None): Start the application and a bounded acceptor.
        shutdown(sockets) (None): Stop accepting before the regular Uvicorn drain.

    Example:
        None.
    """

    queue_rejected = 0
    handoff_errors = 0
    max_handoff = 0.0

    async def serve(self, sockets=None):
        """Release the listener thread even on cancellation outside normal shutdown.

        Args:
            sockets (list): Single bound HTTP listener.

        Returns:
            None.

        Raises:
            asyncio.CancelledError: The server task was cancelled.
        """
        try:
            await super().serve(sockets=sockets)
        finally:
            if hasattr(self, "_stop") and not self._stop.is_set():
                self._stop.set()
                await self._pump
                await asyncio.gather(*self._attaching, return_exceptions=True)

    async def startup(self, sockets=None):
        """Use Uvicorn's lifespan and connection registry with one pre-bound TCP socket.

        Args:
            sockets (list): Single listener owned by this worker.

        Returns:
            None.

        Raises:
            ValueError: The configuration is not a single bounded HTTP listener.
        """
        if not sockets or len(sockets) != 1 or not self.config.limit_concurrency or self.config.ssl:
            raise ValueError("Expected one bounded plain HTTP listener")
        # An empty list starts lifespan without registering a competing accept callback.
        await super().startup(sockets=[])
        self._stop = threading.Event()
        self._slots = threading.BoundedSemaphore(self.config.limit_concurrency)
        self._attaching = set()
        loop = asyncio.get_running_loop()
        try:
            sockets[0].setblocking(False)
            sockets[0].listen(self.config.backlog)
            self._pump = loop.run_in_executor(None, self._accept, loop, sockets[0])
            self._pump.add_done_callback(self._finished)
        except BaseException:
            await super().shutdown(sockets=sockets)
            raise

    def _finished(self, future):
        """Stop the worker on listener failure and surface the exception at shutdown.

        Args:
            future (asyncio.Future): Completed listener operation.

        Returns:
            None.

        Raises:
            None.
        """
        if not self._stop.is_set():
            self.should_exit = True

    def _accept(self, loop, listener):
        """Drain bursts off the event loop and submit bounded groups of sockets.

        Args:
            loop (asyncio.AbstractEventLoop): Application event loop.
            listener (socket.socket): Nonblocking TCP listener.

        Returns:
            None.

        Raises:
            OSError: The listener encountered an unrecoverable error.
        """
        with selectors.DefaultSelector() as selector:
            selector.register(listener, selectors.EVENT_READ)
            while not self._stop.is_set():
                if not selector.select(0.05):
                    continue
                batch = []
                try:
                    for _ in range(self.config.backlog):
                        if self._stop.is_set():
                            break
                        try:
                            client, _ = listener.accept()
                        except (BlockingIOError, InterruptedError):
                            break
                        except ConnectionAbortedError:
                            continue
                        except OSError as exc:
                            if exc.errno not in (errno.EMFILE, errno.ENFILE, errno.ENOBUFS, errno.ENOMEM):
                                raise
                            self._stop.wait(0.05)
                            break
                        # One reservation covers queueing, attachment and the entire connection.
                        if self._slots.acquire(blocking=False):
                            batch.append((client, time.monotonic()))
                        else:
                            self.queue_rejected += 1
                            increment("connection_rejections")
                            client.close()
                finally:
                    if batch:
                        loop.call_soon_threadsafe(self._schedule, batch)

    def _schedule(self, batch):
        """Create transports only on the application event loop.

        Args:
            batch (list): Clients and their acceptance times.

        Returns:
            None.

        Raises:
            None.
        """
        for client, accepted in batch:
            if self._stop.is_set():
                client.close()
                self._slots.release()
                continue
            task = asyncio.create_task(self._attach(client, accepted))
            self._attaching.add(task)
            task.add_done_callback(self._attaching.discard)

    async def _attach(self, client, accepted):
        """Hand one client to the configured Uvicorn HTTP protocol.

        Args:
            client (socket.socket): Connected client with a reserved slot.
            accepted (float): Monotonic timestamp of acceptance.

        Returns:
            None.

        Raises:
            asyncio.CancelledError: Shutdown interrupted the handoff.
        """
        protocol = None
        try:
            lag = time.monotonic() - accepted
            self.max_handoff = max(self.max_handoff, lag)
            if lag >= 10:
                raise TimeoutError("Expired before HTTP attachment")
            protocol = self.config.http_protocol_class(
                config=self.config, server_state=self.server_state, app_state=self.lifespan.state
            )
            protocol.admission = self._slots
            protocol.accepted_at = accepted
            await asyncio.get_running_loop().connect_accepted_socket(lambda: protocol, client)
        except BaseException as exc:
            self.handoff_errors += 1
            if protocol is None or protocol.admission is not None:
                if protocol is not None:
                    protocol.admission = None
                self._slots.release()
            if protocol is not None and protocol.transport is not None:
                protocol.transport.abort()
            else:
                client.close()
            if not isinstance(exc, OSError):
                raise

    async def shutdown(self, sockets=None):
        """Stop TCP admission before draining HTTP requests and lifespan.

        Args:
            sockets (list): Bound listener supplied on startup.

        Returns:
            None.

        Raises:
            OSError: Listener failure encountered while serving.
        """
        self._stop.set()
        try:
            await self._pump
        finally:
            # The executor queues all handoffs before publishing completion.
            await asyncio.gather(*self._attaching, return_exceptions=True)
            await super().shutdown(sockets=sockets)


def server_for(config):
    """Use the dedicated acceptor only for large macOS HTTP socket budgets.

    Args:
        config (uvicorn.Config): Single worker listener configuration.

    Returns:
        uvicorn.Server: Selected worker.

    Raises:
        None.
    """
    if sys.platform == "darwin" and (config.limit_concurrency or 0) > 1024:
        return BurstServer(config)
    return uvicorn.Server(config)


def listener_options(sockets: int) -> dict[str, str | int]:
    """Use the same burst admission settings for real and disposable workers.

    Args:
        sockets (int): Configured upper bound for accepted connections.

    Returns:
        dict: Uvicorn event loop and requested listen backlog.

    Raises:
        None.
    """
    # A busy keep-alive workload can starve a listener accepting one connection
    # per loop turn, seen with the automatic loop on macOS and with uvloop on
    # Ubuntu. The asyncio selector loop drains pending accepts in a batch, at a
    # cost in throughput. The kernel can still clamp the requested backlog.
    return {
        "loop": "asyncio",
        "backlog": max(2048, sockets),
    }


def serve(app: FastAPI, host: str, port: int, root_path: str = "") -> None:
    """Start a single application worker.

    Args:
        app (FastAPI): Configured Lattice application.
        host (str): Network interface to bind.
        port (int): TCP port.
        root_path (str): Path prefix stripped by the ingress.

    Returns:
        None.

    Raises:
        OSError: The listening socket cannot be created.
    """
    options = dict(
        host=host,
        port=port,
        root_path=root_path,
        http=BoundedHTTPProtocol,
        limit_concurrency=app.state.max_connections,
        proxy_headers=False,
        access_log=False,
        timeout_graceful_shutdown=45,
        **listener_options(app.state.max_connections),
    )
    if sys.platform == "darwin" and app.state.max_connections > 1024:
        config = uvicorn.Config(app, **options)
        with config.bind_socket() as listener:
            server_for(config).run(sockets=[listener])
    else:
        uvicorn.run(app, **options)
