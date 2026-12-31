"""Verify bounded HTTP handler and socket admission.

Exercise the real application and Uvicorn parser without opening TCP listeners.

Class:
    None.

Method:
    test_listener_selection(tmp_path, monkeypatch) (None): Verify production and worker loop selection.
    test_burst_capacity(tmp_path) (None): Exercise admission, rejection, recovery and shutdown.
    test_expired_handoff(tmp_path) (None): Release a reservation after a delayed handoff.
    test_socket_diagnostics(tmp_path) (None): Verify admission and timeout counters.
    test_limits(monkeypatch) (None): Validate the configuration and listener wiring.
    test_http_admission(tmp_path) (None): Check rejection, policy, metrics and recovery under load.
    test_stream_cancellation() (None): Hold admission through streaming and release it on cancellation.
    test_socket_budget_and_pipelining(tmp_path) (None): Protect admitted sockets and pace queued retries.

Var:
    None.

Example:
    None.
"""

import asyncio
import httpx
import pytest
import socket
import time
from collections import Counter, deque
from unittest.mock import AsyncMock, Mock, patch

from uvicorn import Config
from uvicorn.server import ServerState

from app import Application
from configurations.runtime import Settings
from configurations.transport import BoundedHTTPProtocol, BurstServer, listener_options, serve, server_for
from middlewares.request.concurrency import HTTPConcurrencyMiddleware
from utilities.hmac import DeviceHMAC
from utilities.metrics import _COUNTERS
from utilities.request.context import get_request_context


def test_limits(monkeypatch):
    """Validate the configuration and listener wiring.

    Args:
        monkeypatch (Any): Isolate process settings during this test.

    Returns:
        None.

    Raises:
        None.
    """
    assert (Settings().max_in_flight, Settings().max_connections) == (64, 512)
    # Fractional counters can step past zero and break semaphore admission.
    for invalid in (1.5, True):
        with pytest.raises(ValueError):
            Settings(max_in_flight=invalid)
        with pytest.raises(ValueError):
            Settings(max_connections=invalid)
        with pytest.raises(ValueError):
            HTTPConcurrencyMiddleware(AsyncMock(), max_in_flight=invalid)
    monkeypatch.setenv("LATTICE_MAX_IN_FLIGHT", "2")
    monkeypatch.setenv("LATTICE_MAX_CONNECTIONS", "4")
    settings = Settings.from_env()
    assert (settings.max_in_flight, settings.max_connections) == (2, 4)
    with patch("configurations.transport.uvicorn.run") as run:
        serve(Application(settings), "127.0.0.1", 8000)
    assert run.call_args.kwargs["limit_concurrency"] == 4
    assert run.call_args.kwargs["http"] is BoundedHTTPProtocol
    assert run.call_args.kwargs["proxy_headers"] is False
    for active, sockets in (("0", "4"), ("2", "1"), ("2", "-1"), ("invalid", "4")):
        monkeypatch.setenv("LATTICE_MAX_IN_FLIGHT", active)
        monkeypatch.setenv("LATTICE_MAX_CONNECTIONS", sockets)
        with pytest.raises(ValueError):
            Settings.from_env()


@pytest.mark.asyncio
async def test_http_admission(tmp_path):
    """Check rejection, policy, metrics and recovery under load.

    Args:
        tmp_path (Path): Isolated local storage directory.

    Returns:
        None.

    Raises:
        None.
    """
    token = "m" * 40
    app = Application(Settings(local_directory=tmp_path, max_in_flight=1, metrics_token=token))
    started = asyncio.Event()
    released = asyncio.Event()

    async def held_probe():
        """Keep one admitted request active.

        Args:
            None.

        Returns:
            bool: The dependency is available after release.

        Raises:
            None.
        """
        started.set()
        await released.wait()
        return True

    async def unread():
        """Fail the test on any consumption of the request body.

        Args:
            None.

        Returns:
            AsyncIterator[bytes]: A body that must stay unread.

        Raises:
            AssertionError: The server tried to read a rejected request.
        """
        pytest.fail("A rejected request consumed a body")
        yield b"unread"

    app.state.readiness.execute = held_probe
    headers = {"x-reference-id": "test", "x-device-fingerprint": DeviceHMAC.from_env().issue()}
    before = _COUNTERS["http_concurrency_rejections"]
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="https://test", headers=headers
        ) as client,
    ):
        held = asyncio.create_task(client.get("/ready"))
        try:
            await asyncio.wait_for(started.wait(), 2)
            responses = await asyncio.gather(
                *(client.get("/health", headers={"x-reference-id": str(i)}) for i in range(32))
            )
            assert len({r.headers["x-transaction-id"] for r in responses}) == len(responses)
            for index, response in enumerate(responses):
                assert response.status_code == 503
                assert response.headers["retry-after"] == "1"
                assert response.headers["x-reference-id"] == response.json()["referenceUrn"] == str(index)
                assert response.headers["x-transaction-id"] == response.json()["transactionUrn"]
                assert response.headers["x-frame-options"] == "DENY"
                assert "strict-transport-security" in response.headers
                assert "connection" not in response.headers
            invalid = await client.get("/health", headers={"x-device-fingerprint": "invalid"})
            assert invalid.status_code == 400
            upload = await client.post("/private", content=unread())
            assert upload.status_code == 503 and upload.headers["connection"] == "close"
            framed = await client.request("GET", "/health", content=unread())
            assert framed.status_code == 503 and framed.headers["connection"] == "close"
            assert (await client.get("/metrics")).status_code == 401
            metrics = await client.get("/metrics", headers={"authorization": f"Bearer {token}"})
            assert f"lattice_http_concurrency_rejections_total {before + 34}\n" in metrics.text
            assert get_request_context("urn") is None
        finally:
            released.set()
            assert (await held).status_code == 200
        assert (await client.get("/health")).status_code == 200
        assert (await client.get("/health", headers={"x-agent": "invalid"})).status_code == 403
        assert (await client.get("/private")).status_code == 401


@pytest.mark.asyncio
async def test_stream_cancellation():
    """Hold admission through streaming and release it on cancellation.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    started = asyncio.Event()

    async def stream(scope, receive, send):
        """Hold the response open after the first chunk.

        Args:
            scope (Scope): Request metadata.
            receive (Receive): Read an ASGI event.
            send (Send): Write an ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        await send({"type": "http.response.start", "status": 200})
        await send({"type": "http.response.body", "body": b"chunk", "more_body": True})
        started.set()
        await asyncio.Event().wait()

    downstream = AsyncMock(side_effect=stream)
    middleware = HTTPConcurrencyMiddleware(downstream, max_in_flight=1)
    scope = {"type": "http", "method": "GET", "headers": []}
    task = asyncio.create_task(middleware(scope, AsyncMock(), AsyncMock()))
    try:
        await asyncio.wait_for(started.wait(), 2)
        send = AsyncMock()
        await middleware(scope, AsyncMock(), send)
        assert send.await_args_list[0].args[0]["status"] == 503
        assert downstream.await_count == 1
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    downstream.side_effect = RuntimeError("failure")
    with pytest.raises(RuntimeError, match="failure"):
        await middleware(scope, AsyncMock(), AsyncMock())
    downstream.side_effect = None
    await middleware(scope, AsyncMock(), AsyncMock())
    assert downstream.await_count == 3


@pytest.mark.asyncio
async def test_socket_budget_and_pipelining(tmp_path):
    """Protect admitted sockets and pace queued retries.

    Args:
        tmp_path (Path): Isolated local storage directory.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path, max_in_flight=1, max_connections=2))
    config = Config(app, limit_concurrency=2, log_config=None, proxy_headers=False, ws="none")
    state = ServerState()
    device = DeviceHMAC.from_env().issue()
    request = (
        f"GET /health HTTP/1.1\r\nHost: localhost\r\nX-Reference-ID: test\r\nX-Device-Fingerprint: {device}\r\n\r\n"
    ).encode()
    started = asyncio.Event()
    release = asyncio.Event()

    async def blocked():
        """Signal admission before allowing readiness to complete.

        Args:
            None.

        Returns:
            bool: Availability of the test dependency.

        Raises:
            None.
        """
        started.set()
        await release.wait()
        return True

    def connect():
        """Attach a client to Uvicorn with a test transport.

        Args:
            None.

        Returns:
            BoundedHTTPProtocol: Client protocol for this worker.

        Raises:
            None.
        """
        protocol = BoundedHTTPProtocol(config, state, {})
        transport = Mock(spec=asyncio.Transport)
        transport.get_extra_info.return_value = None
        transport.is_closing.return_value = False
        protocol.connection_made(transport)
        return protocol

    app.state.readiness.execute = blocked
    async with app.router.lifespan_context(app):
        first, second, extra = connect(), connect(), connect()
        try:
            extra.transport.close.assert_called_once()
            extra.connection_lost(None)
            first.data_received(request.replace(b"/health", b"/ready"))
            await asyncio.wait_for(started.wait(), 2)
            held = set(state.tasks)
            second.data_received(request + request)
            await asyncio.gather(*(state.tasks - held))
            assert b"503 Service Unavailable" in second.transport.write.call_args_list[0].args[0]
            assert second.retry_timer is not None
            assert second.transport.pause_reading.called
            assert not second.transport.resume_reading.called
            release.set()
            await asyncio.gather(*held)
            assert b"200 OK" in first.transport.write.call_args_list[0].args[0]
            second.retry_timer.cancel()
            second._resume_requests()
            await asyncio.gather(*state.tasks)
            assert any(b"200 OK" in call.args[0] for call in second.transport.write.call_args_list)
            assert state.total_requests == 3

            # A client that disconnects before its retry must leave no timer,
            # consume no slot and count exactly one completed refusal.
            started.clear()
            release.clear()
            first.data_received(request.replace(b"/health", b"/ready"))
            await asyncio.wait_for(started.wait(), 2)
            held = set(state.tasks)
            second.data_received(request)
            await asyncio.gather(*(state.tasks - held))
            pending = second.retry_timer
            assert pending is not None
            second.connection_lost(None)
            assert pending.cancelled() and state.total_requests == 4
            release.set()
            await asyncio.gather(*held)
            assert state.total_requests == 5
            assert first.header_deadline is None
            first.data_received(b"GET /health HT")
            timer = first.header_deadline
            assert timer is not None
            first.data_received(b"TP/1.1")
            assert timer is first.header_deadline
            first._expire_headers()
            first.transport.close.assert_called_once()
            first.connection_lost(None)
            assert timer.cancelled()
            replacement = connect()
            replacement.transport.close.assert_not_called()
            replacement._expire_headers()
            replacement.transport.close.assert_called_once()
        finally:
            release.set()
            await asyncio.gather(*state.tasks)
            for protocol in list(state.connections):
                protocol.connection_lost(None)
        assert not state.connections


def test_listener_selection(tmp_path, monkeypatch):
    """The real server and disposable worker must choose the same macOS event loop.

    Args:
        tmp_path (Path): Temporary application data.
        monkeypatch (Any): Isolate worker settings and platform selection.

    Returns:
        None.

    Raises:
        None.
    """
    from scripts.wrk_server import _serve

    monkeypatch.delenv("WRK_JWT_SECRET", raising=False)
    monkeypatch.delenv("WRK_PAYLOAD", raising=False)
    listener = Mock()
    listener.getsockname.return_value = ("127.0.0.1", 54000)
    with patch("configurations.transport.sys", platform="darwin"):
        with patch("configurations.transport.uvicorn.run") as run:
            serve(Application(Settings(local_directory=tmp_path)), "127.0.0.1", 8000)
        assert run.call_args.kwargs["loop"] == "asyncio"
        assert run.call_args.kwargs["limit_concurrency"] == 512
        assert run.call_args.kwargs["backlog"] == 2048
        with patch("scripts.wrk_server.logger"), patch("uvicorn.Server.run", autospec=True) as start:
            _serve(listener, tmp_path, 2112, False)
        config = start.call_args.args[0].config
        assert start.call_args.kwargs["sockets"] == [listener]
        assert isinstance(start.call_args.args[0], BurstServer)
        assert type(server_for(Config(app=None, limit_concurrency=512))) is not BurstServer
        assert config.loop == "asyncio"
        assert config.backlog == config.limit_concurrency == 2112
        assert config.timeout_keep_alive == 5
    with patch("configurations.transport.sys", platform="linux"):
        assert listener_options(512) == {"loop": "asyncio", "backlog": 2048}
        assert not isinstance(server_for(config), BurstServer)


@pytest.mark.asyncio
async def test_socket_diagnostics(tmp_path):
    """Record admission, header and idle closes separately without changing transport policy.

    Args:
        tmp_path (Path): Local documents directory.

    Returns:
        None.

    Raises:
        None.
    """
    from scripts.wrk_server import _MeasuredProtocol

    app = Application(Settings(local_directory=tmp_path, max_connections=2, max_in_flight=1))
    counts = app.state.wrk_connections = Counter()
    config = Config(app, http=_MeasuredProtocol, limit_concurrency=2, log_config=None, proxy_headers=False)
    state = ServerState()

    def connect():
        """Attach a transport with observable close state.

        Args:
            None.

        Returns:
            _MeasuredProtocol: A protocol held in the worker connection set.

        Raises:
            None.
        """
        protocol = _MeasuredProtocol(config, state, {})
        transport = Mock(spec=asyncio.Transport)
        transport.get_extra_info.return_value = None
        transport.is_closing.side_effect = lambda: transport.close.called
        protocol.connection_made(transport)
        return protocol

    async with app.router.lifespan_context(app):
        first, second, extra = connect(), connect(), connect()
        try:
            assert counts["accepted"] == counts["peak"] == 2
            assert counts["rejected"] == 1 and extra.transport.close.called
            extra.connection_lost(None)
            first._expire_headers()
            first.connection_lost(None)
            assert counts["header_expired"] == counts["no_request"] == 1
            device = DeviceHMAC.from_env().issue()
            second.data_received(
                f"GET /health HTTP/1.1\r\nHost: localhost\r\nX-Reference-ID: test\r\nX-Device-Fingerprint: {device}\r\n\r\n".encode()
            )
            await asyncio.gather(*state.tasks)
            assert b"200 OK" in second.transport.write.call_args_list[0].args[0]
            second.timeout_keep_alive_handler()
            second.connection_lost(None)
            assert counts["idle_expired"] == 1 and counts["no_request"] == 1
            assert counts["open"] == counts["transport_errors"] == 0
            assert not state.connections
        finally:
            for protocol in list(state.connections):
                protocol.connection_lost(None)


@pytest.mark.asyncio
async def test_burst_capacity(tmp_path):
    """Exercise the actual selector thread, H11 and lifespan through connected socket pairs.

    Args:
        tmp_path (Path): Local documents directory.

    Returns:
        None.

    Raises:
        None.
    """
    from scripts.wrk_server import _MeasuredProtocol

    app = Application(Settings(local_directory=tmp_path, max_connections=1, max_in_flight=1))
    counts = app.state.wrk_connections = Counter()
    config = Config(app, http=_MeasuredProtocol, limit_concurrency=1, log_config=None, access_log=False)
    config.load()
    server = BurstServer(config)
    server.lifespan = config.lifespan_class(config)
    loop = asyncio.get_running_loop()
    reader, writer = socket.socketpair()
    pairs = [socket.socketpair() for _ in range(3)]
    clients, peers = zip(*pairs)
    for client in clients:
        client.setblocking(False)
    pending = deque(peers)
    reader.setblocking(False)
    listener = Mock()
    listener.fileno.return_value = reader.fileno()
    listener.close.side_effect = reader.close

    def accept():
        """Signal an arrival by consuming a single byte from the trigger.

        Args:
            None.

        Returns:
            tuple: Accepted socket and a loopback address.

        Raises:
            BlockingIOError: No arrivals are ready.
        """
        reader.recv(1)
        return pending.popleft(), ("127.0.0.1", 12345)

    listener.accept.side_effect = accept
    await server.startup(sockets=[listener])
    try:
        device = DeviceHMAC.from_env().issue()
        request = f"GET /health HTTP/1.1\r\nHost: localhost\r\nX-Device-Fingerprint: {device}\r\nX-Reference-ID: burst\r\n\r\n".encode()
        writer.sendall(b"ab")
        async with asyncio.timeout(5):
            assert await loop.sock_recv(clients[1], 1) == b""
            assert server.queue_rejected == 1
            await loop.sock_sendall(clients[0], request)
            assert b"200 OK" in await loop.sock_recv(clients[0], 4096)
            clients[0].close()
            while counts["open"]:
                await asyncio.sleep(0.001)
            writer.sendall(b"c")
            await loop.sock_sendall(clients[2], request)
            assert b"200 OK" in await loop.sock_recv(clients[2], 4096)
            assert counts["peak"] == 1 and counts["accepted"] == 2
    finally:
        await asyncio.wait_for(server.shutdown(sockets=[listener]), 5)
        writer.close()
        for pair in pairs:
            for sock in pair:
                sock.close()
    assert not server.server_state.connections
    assert not server._attaching and server._pump.done()
    assert not server.handoff_errors and not counts["open"]


@pytest.mark.asyncio
async def test_expired_handoff(tmp_path):
    """An expired socket must release its slot without extending the ten-second deadline.

    Args:
        tmp_path (Path): Local documents directory.

    Returns:
        None.

    Raises:
        None.
    """
    from threading import BoundedSemaphore

    server = BurstServer(Config(Application(Settings(local_directory=tmp_path)), limit_concurrency=1))
    server._slots = BoundedSemaphore(1)
    assert server._slots.acquire(blocking=False)
    client = Mock()
    await server._attach(client, time.monotonic() - 11)
    client.close.assert_called_once()
    assert server.handoff_errors == 1
    assert server._slots.acquire(blocking=False)
