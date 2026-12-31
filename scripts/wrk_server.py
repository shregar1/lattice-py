"""Serve a disposable loopback application for a single native wrk step.

Run through python -m utilities.wrk. The parent reserves a loopback socket and
supplies a clean environment, short-lived credentials and a private directory.

Class:
    None.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import asyncio
import errno
import os
import resource
import socket
import sys
import time
import uvicorn
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path

from starlette.responses import Response

from app import Application
from configurations.runtime import Settings
from configurations.transport import BoundedHTTPProtocol, listener_options, server_for
from constants.middleware import RateLimit
from startup import logger
from utilities.wrk_metrics import PAYLOAD, benchmark_body


class _MeasuredProtocol(BoundedHTTPProtocol):
    """Record connection admission and server-initiated closes in a disposable worker.

    Attributes:
        admitted (bool): Whether this socket acquired a slot.

    Methods:
        connection_made(transport) (None): Count admitted and rejected clients.
        connection_lost(exc) (None): Release the measurement and count transport failures.
        timeout_keep_alive_handler() (None): Count idle expirations separately.

    Example:
        None.
    """

    admitted = False

    def connection_made(self, transport):
        """Measure how long it takes to accept a burst without delaying traffic.

        Args:
            transport (asyncio.Transport): Accepted socket transport.

        Returns:
            None.

        Raises:
            None.
        """
        super().connection_made(transport)
        counts = self.config.app.state.wrk_connections
        if transport.is_closing():
            counts["rejected"] += 1
            return
        self.admitted = True
        now = self.loop.time()
        counts.setdefault("first", now)
        counts["accepted"] += 1
        counts["open"] += 1
        if counts["open"] > counts["peak"]:
            counts["peak"] = counts["open"]
            counts["peak_after"] = now - counts["first"]

    def connection_lost(self, exc):
        """Track early closes and transport errors separately from client counters.

        Args:
            exc (Exception | None): Transport failure reported by the event loop.

        Returns:
            None.

        Raises:
            None.
        """
        if self.admitted:
            counts = self.config.app.state.wrk_connections
            counts["open"] -= 1
            counts["no_request"] += int(self.scope is None)
            if exc is not None:
                # Use the same clock and origin as peak_after_s to identify teardown resets.
                elapsed = self.loop.time() - counts["first"]
                counts.setdefault("first_error_after", elapsed)
                counts["last_error_after"] = elapsed
                counts["transport_errors"] += 1
                counts["error_before_request"] += int(self.scope is None)
                code = getattr(exc, "errno", None)
                if code == errno.ECONNRESET:
                    counts["reset"] += 1
                elif code == errno.EPIPE:
                    counts["broken_pipe"] += 1
                else:
                    counts["other_error"] += 1
            self.admitted = False
        super().connection_lost(exc)

    def _expire_headers(self):
        """Track incomplete requests closed by the header deadline.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        was_open = not self.transport.is_closing()
        super()._expire_headers()
        if was_open and self.transport.is_closing():
            self.config.app.state.wrk_connections["header_expired"] += 1

    def timeout_keep_alive_handler(self):
        """Track idle keep-alive closures without changing their deadline.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if not self.transport.is_closing():
            self.config.app.state.wrk_connections["idle_expired"] += 1
        super().timeout_keep_alive_handler()


def _serve(listener, directory, sockets, policy):
    """Run a temporary application with no dependency on a developer's live service.

    Args:
        listener (socket.socket): Socket already bound by the parent process.
        directory (Path): Scratch directory owned by the launcher.
        sockets (int): Bound on simultaneous transport connections.
        policy (bool): Use the normal service budgets.

    Returns:
        None.

    Raises:
        ValueError: The launcher socket or benchmark limits are invalid.
    """
    if listener.getsockname()[0] != "127.0.0.1" or not 512 <= sockets <= 2112 or (policy and sockets != 512):
        raise ValueError("Expected a bounded loopback benchmark socket")
    logger.remove()
    logger.add(os.devnull, diagnose=False, backtrace=False)
    settings = Settings(
        local_directory=directory / "documents",
        max_connections=sockets,
        jwt_secret=os.environ.get("WRK_JWT_SECRET", ""),
        http_compression=os.environ.get("HTTP_COMPRESSION", "br,gzip"),
        http_compression_min_bytes=int(os.environ.get("HTTP_COMPRESSION_MIN_BYTES", "1024")),
    )
    if "WRK_JWT_SECRET" in os.environ:
        # This disposable application alone serves the protected compression probe.
        budget = RateLimit.GLOBAL.model_copy(update={"requests": 1_000_000})
        app = Application(settings, rate_limit=budget)
    else:
        app = Application(settings)
    counts = app.state.wrk_connections = Counter()
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=listener.getsockname()[1],
        http=_MeasuredProtocol,
        **listener_options(sockets),
        limit_concurrency=sockets,
        access_log=False,
        proxy_headers=False,
        log_level="warning",
    )
    if os.environ.get("WRK_PAYLOAD") == "1":
        content = benchmark_body()

        @app.get(PAYLOAD, include_in_schema=False)
        async def payload():
            """Serve a fixed protected response in the disposable worker only.

            Args:
                None.

            Returns:
                Response: Identical plain bytes before middleware negotiates encoding.

            Raises:
                None.
            """
            return Response(content, media_type="application/json")

    # Uvicorn re-raises SIGTERM after graceful shutdown. Emit the counters
    # while ASGI is draining, before the signal reaches the process again.
    original_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def measured_lifespan(application):
        """Measure server CPU time across the active lifetime of this worker.

        Args:
            application (Application): Disposable local service.

        Returns:
            Iterator: Original lifespan state.

        Raises:
            None.
        """
        async with original_lifespan(application) as state:
            loop = type(asyncio.get_running_loop())
            print(
                f"Listener loop={loop.__module__}.{loop.__name__} requested_backlog={config.backlog} "
                f"socket_limit={sockets} keepalive_seconds={config.timeout_keep_alive} "
                f"acceptor={type(server).__name__}",
                flush=True,
            )
            started = time.process_time()
            try:
                yield state
            finally:
                print(
                    f"Connections accepted={counts['accepted']} peak={counts['peak']} "
                    f"peak_after_s={counts['peak_after']:.3f} rejected={counts['rejected']} "
                    f"header_expired={counts['header_expired']} idle_expired={counts['idle_expired']} "
                    f"no_request={counts['no_request']} transport_errors={counts['transport_errors']}",
                    flush=True,
                )
                print(
                    f"Transport errors first_after_s={counts['first_error_after']:.3f} "
                    f"last_after_s={counts['last_error_after']:.3f} reset={counts['reset']} "
                    f"broken_pipe={counts['broken_pipe']} other={counts['other_error']} "
                    f"before_request={counts['error_before_request']} "
                    f"queue_rejected={getattr(server, 'queue_rejected', 0)} "
                    f"handoff_errors={getattr(server, 'handoff_errors', 0)} "
                    f"max_handoff_s={getattr(server, 'max_handoff', 0.0):.3f}",
                    flush=True,
                )
                rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                peak_mib = rss / (1024 * 1024 if sys.platform == "darwin" else 1024)
                print(
                    f"Worker serving_cpu_seconds={time.process_time() - started:.3f} "
                    f"process_peak_rss_mib={peak_mib:.2f}",
                    flush=True,
                )

    app.router.lifespan_context = measured_lifespan
    server = server_for(config)
    server.run(sockets=[listener])


if __name__ == "__main__":
    with socket.socket(fileno=int(sys.argv[1])) as bound:
        _serve(bound, Path(os.environ["TMPDIR"]), int(sys.argv[2]), sys.argv[3] == "policy")
