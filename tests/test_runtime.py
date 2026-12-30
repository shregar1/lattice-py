"""Test runtime behavior.

Run these cases with python -m pytest tests/test_runtime.py.

Class:
    None.

Method:
    test_invalid_proxy_configuration_fails_before_accepting_traffic(monkeypatch) (None): Verify that invalid proxy configuration fails before accepting traffic.
    credentials(app, tenant='tenant-a') (dict): Return credentials.
    running(app, root_path='') (Iterator): Return running.
    test_blacklist_startup_snapshot_recovery_and_shutdown(tmp_path) (None): Verify that blacklist startup snapshot recovery and shutdown.
    test_mounted_blacklist_expires_and_recovers_once_per_outage(tmp_path, monkeypatch) (None): Verify that mounted blacklist expires and recovers once per outage.
    test_blacklist_bounds_initial_and_refresh_reads_and_polls_again(monkeypatch) (None): Verify that blacklist bounds initial and refresh reads and polls again.
    test_short_blacklist_lifetime_leaves_time_for_snapshot_read(tmp_path) (None): Verify that short blacklist lifetime leaves time for snapshot read.
    test_scanner_deadline_includes_transport_close_and_recovers(tmp_path, monkeypatch, stall) (None): Verify that scanner deadline includes transport close and recovers.
    test_login_is_public_for_configured_path_and_method_only() (None): Verify that login is public for configured path and method only.
    test_mounted_upload_concurrency_rejects_before_body_read_and_releases(tmp_path, monkeypatch) (None): Verify that mounted upload concurrency rejects before body read and releases.
    test_dependency_failures_affect_readiness_only(tmp_path) (None): Verify that dependency failures affect readiness only.
    test_shutdown_closes_remaining_clients_when_one_disconnect_fails(tmp_path, monkeypatch) (None): Verify that shutdown closes remaining clients when one disconnect fails.
    test_rate_limit_exempts_probes_and_resets_after_window(tmp_path, monkeypatch) (None): Verify that rate limit exempts probes and resets after window.
    test_brotli_negotiation_through_complete_middleware_stack(tmp_path) (None): Verify that brotli negotiation through complete middleware stack.
    test_unhandled_failure_preserves_correlation_and_redacts_logs(tmp_path) (None): Verify that unhandled failure preserves correlation and redacts logs.
    test_shutdown_retries_owned_redis_clients_once(tmp_path, monkeypatch) (None): Verify that shutdown retries owned redis clients once.
    test_persistent_redis_close_timeout_surfaces_after_cleanup(tmp_path, monkeypatch) (None): Verify that persistent redis close timeout surfaces after cleanup.

Var:
    None.

Example:
    None.
"""

import asyncio
import brotli
import httpx
import pytest
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from fastapi import Request
from starlette.responses import PlainTextResponse, StreamingResponse

from app import Application
from configurations.runtime import Settings
from constants.api.agent_access import APIAgentAccess
from constants.api.definition import APIDefinition
from dtos.middleware.rate_limit import RateLimitDTO
from factories.utility import UtilityFactory
from middlewares.auth.jwt import JWTAuthenticationMiddleware
from models.blacklist import Blacklist
from repositories.blacklist import BlacklistRepository
from utilities.document.scanner import DocumentScanner, ScanUnavailable
from utilities.hmac import DeviceHMAC
from utilities.security.blacklist import BlacklistUtility


def test_invalid_proxy_configuration_fails_before_accepting_traffic(monkeypatch):
    """Verify that invalid proxy configuration fails before accepting traffic.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("TRUSTED_PROXY_CIDRS", "invalid")
    with pytest.raises(ValueError, match="invalid"):
        Application(Settings())


def credentials(app, tenant="tenant-a"):
    """Return credentials.

    Args:
        app (Any): Application that owns the request lifecycle.
        tenant (str): Tenant.

    Returns:
        dict: Credentials result.

    Raises:
        None.
    """
    token = app.state.jwt.create_access_token("user", user_type_code="ADMIN", tenant_urn=tenant)
    return {"authorization": f"Bearer {token}"}


@asynccontextmanager
async def running(app, root_path=""):
    """Return running.

    Args:
        app (Any): Application that owns the request lifecycle.
        root_path (str): Root path.

    Returns:
        Iterator: Values yielded during running.

    Raises:
        None.
    """

    @app.get("/identity")
    async def identity(request: Request):
        """Return identity.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            dict: Identity result.

        Raises:
            None.
        """
        return {"tenant": request.state.tenant_urn}

    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"},
            transport=httpx.ASGITransport(app=app, root_path=root_path),
            base_url=f"http://test{root_path}/",
        ) as client,
    ):
        yield client


@pytest.mark.asyncio
async def test_blacklist_startup_snapshot_recovery_and_shutdown(tmp_path):
    """Verify that blacklist startup snapshot recovery and shutdown.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    repository = AsyncMock(spec=BlacklistRepository)
    repository.list.side_effect = [
        ConnectionError("startup outage"),
        [Blacklist(type="tenant", value="tenant-a")],
        ConnectionError("refresh outage"),
        [],
    ]
    app = Application(Settings(local_directory=tmp_path), blacklist_repository=repository)
    policy = app.state.blacklist
    tenant = credentials(app)
    async with running(app) as client:
        poller = policy._task
        assert poller is not None and not poller.done()
        assert (await client.get("/health")).json() == {"status": "ok"}
        assert (await client.get("/ready")).status_code == 503
        assert (await client.get("/identity", headers=tenant)).status_code == 503

        await policy.refresh()
        snapshot = policy.loaded_at
        assert snapshot is not None
        assert (await client.get("/ready")).json() == {"status": "ready"}
        assert (await client.get("/identity", headers=tenant)).status_code == 403
        allowed = await client.get("/identity", headers=credentials(app, "tenant-b"))
        assert allowed.json() == {"tenant": "tenant-b"}

        await policy.refresh()
        assert policy.loaded_at == snapshot
        assert (await client.get("/ready")).status_code == 200
        assert (await client.get("/identity", headers=tenant)).status_code == 403

        await policy.refresh()
        assert (await client.get("/identity", headers=tenant)).json() == {"tenant": "tenant-a"}
        assert (await client.get("/identity")).status_code == 401

    assert poller.cancelled() and policy._task is None


@pytest.mark.asyncio
async def test_mounted_blacklist_expires_and_recovers_once_per_outage(tmp_path, monkeypatch):
    """Verify that mounted blacklist expires and recovers once per outage.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    now = 100
    events = []
    monkeypatch.setattr("utilities.security.blacklist.monotonic", lambda: now)
    monkeypatch.setattr("utilities.security.blacklist.increment", events.append)
    repository = AsyncMock(spec=BlacklistRepository)
    repository.list.side_effect = [[], ConnectionError(), []]
    settings = Settings(local_directory=tmp_path, blacklist_max_stale_seconds=60)
    app = Application(settings, blacklist_repository=repository)
    async with running(app, "/mounted") as client:
        headers = credentials(app)
        now += 59
        await app.state.blacklist.refresh()
        assert (await client.get("/identity", headers=headers)).status_code == 200
        assert (await client.get("/ready")).status_code == 200
        now += 1
        assert (await client.get("/health")).status_code == 200
        assert (await client.get("/ready")).status_code == 503
        assert (await client.get("/identity", headers=headers)).status_code == 503
        assert events == ["blacklist_refresh_failures", "blacklist_stale"]
        await app.state.blacklist.refresh()
        assert (await client.get("/ready")).status_code == 200
        assert (await client.get("/identity", headers=headers)).status_code == 200
        now += 60
        assert not app.state.blacklist.ready
        assert events.count("blacklist_stale") == 2


@pytest.mark.asyncio
async def test_blacklist_bounds_initial_and_refresh_reads_and_polls_again(monkeypatch):
    """Verify that blacklist bounds initial and refresh reads and polls again.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    events = []
    monkeypatch.setattr("utilities.security.blacklist.increment", events.append)
    repository = AsyncMock(spec=BlacklistRepository)
    loaded = asyncio.Event()
    attempts = 0

    async def snapshot():
        """Return snapshot.

        Args:
            None.

        Returns:
            Any: Snapshot result.

        Raises:
            None.
        """
        nonlocal attempts
        attempts += 1
        if attempts in (1, 3):
            await asyncio.Event().wait()
        loaded.set()
        return [Blacklist(type="tenant", value="tenant-a")] if attempts == 2 else []

    repository.list.side_effect = snapshot
    policy = BlacklistUtility(refresh_seconds=0.01, read_timeout_seconds=0.02)
    try:
        await asyncio.wait_for(policy.start(repository), 1)
        assert not policy.ready
        await asyncio.wait_for(loaded.wait(), 1)
        assert policy.ready and policy.is_blocked("tenant", "tenant-a")
        loaded.clear()
        await asyncio.wait_for(loaded.wait(), 1)
        assert policy.ready and not policy.is_blocked("tenant", "tenant-a")
        assert events == ["blacklist_refresh_failures", "blacklist_refresh_failures"]
    finally:
        await policy.stop()


def test_short_blacklist_lifetime_leaves_time_for_snapshot_read(tmp_path):
    """Verify that short blacklist lifetime leaves time for snapshot read.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path, blacklist_max_stale_seconds=10))
    policy = app.state.blacklist
    assert 0 < policy.refresh_seconds + policy.read_timeout_seconds < 10


@pytest.mark.asyncio
@pytest.mark.parametrize("stall", ["drain", "read", "close"])
async def test_scanner_deadline_includes_transport_close_and_recovers(tmp_path, monkeypatch, stall):
    """Verify that scanner deadline includes transport close and recovers.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.
        stall (Any): Test fixture for stall.

    Returns:
        None.

    Raises:
        None.
    """
    blocked = asyncio.Event()
    scanner = DocumentScanner(tmp_path / "socket", timeout=0.02)
    writer = Mock(
        drain=AsyncMock(side_effect=blocked.wait if stall == "drain" else None),
        wait_closed=AsyncMock(side_effect=blocked.wait),
    )
    reader = AsyncMock()
    reader.readuntil.return_value = b"stream: OK\0"
    if stall == "read":

        async def stalled_read(*_):
            """Process stalled read.

            Args:
                _ (tuple): _.

            Returns:
                None.

            Raises:
                None.
            """
            await blocked.wait()

        reader.readuntil.side_effect = stalled_read
    recovered = Mock(drain=AsyncMock(), wait_closed=AsyncMock())
    healthy = AsyncMock()
    healthy.readuntil.return_value = b"stream: OK\0"
    monkeypatch.setattr(
        asyncio, "open_unix_connection", AsyncMock(side_effect=[(reader, writer), (healthy, recovered)])
    )
    with pytest.raises(ScanUnavailable):
        await asyncio.wait_for(scanner.scan(b"test"), 1)
    writer.transport.abort.assert_called_once_with()
    await scanner.scan(b"test")
    recovered.wait_closed.assert_awaited_once()


@pytest.mark.asyncio
async def test_login_is_public_for_configured_path_and_method_only():
    """Verify that login is public for configured path and method only.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    protected = APIDefinition.DOCUMENT_UPLOAD
    login = protected.model_copy(update={"agent_access": APIAgentAccess.LOGIN})
    path = login.url.format(urn=uuid4())
    for apis, expected in [([], 401), ([protected], 401), ([login], 200), ([login, protected], 401)]:
        middleware = JWTAuthenticationMiddleware(PlainTextResponse("ok"), jwt_utility=Mock(), apis=apis)
        transport = httpx.ASGITransport(app=middleware, root_path="/mounted")
        async with httpx.AsyncClient(transport=transport, base_url="http://test/mounted/") as client:
            assert (await client.post(path)).status_code == expected
            assert (await client.get(path)).status_code == 401
            assert (await client.post("/other")).status_code == 401


@pytest.mark.asyncio
async def test_mounted_upload_concurrency_rejects_before_body_read_and_releases(tmp_path, monkeypatch):
    # Mounted upload rules override the generic file limit.
    """Verify that mounted upload concurrency rejects before body read and releases.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("PAYLOAD_MAX_FILE_BYTES", "1")
    entered, release = asyncio.Event(), asyncio.Event()

    async def pause_upload(*args, **kwargs):
        """Process pause upload.

        Args:
            args (tuple): Additional positional arguments.
            kwargs (dict): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        entered.set()
        await release.wait()

    async def unread_body():
        """Return unread body.

        Args:
            None.

        Returns:
            Iterator: Values yielded during unread body.

        Raises:
            None.
        """
        pytest.fail("A rejected upload must not read the multipart body")
        yield b""

    storage = AsyncMock()
    storage.upload_bytes.side_effect = pause_upload
    app = Application(Settings(local_directory=tmp_path, max_concurrent_uploads=1), storage=storage)
    headers = credentials(app)
    files = {"file": ("receipt.txt", b"abc", "text/plain")}
    path = APIDefinition.DOCUMENT_UPLOAD.url
    async with running(app, "/mounted") as client:

        async def forbidden():
            """Process forbidden.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            token = app.state.jwt.create_access_token("user", user_type_code="USER")
            response = await client.post(
                path.format(urn=uuid4()),
                content=unread_body(),
                headers={
                    "authorization": f"Bearer {token}",
                    "content-type": "multipart/form-data; boundary=test",
                },
            )
            assert response.status_code == 403
            assert response.json()["responseKey"] == "FORBIDDEN"

        await forbidden()
        first = asyncio.create_task(client.post(path.format(urn=uuid4()), files=files, headers=headers))
        try:
            await asyncio.wait_for(entered.wait(), timeout=2)
            await forbidden()
            result = await client.post(
                path.format(urn=uuid4()),
                content=unread_body(),
                headers={**headers, "content-type": "multipart/form-data; boundary=test"},
            )
            assert result.status_code == 503
            assert result.headers["retry-after"] == "1"
            assert (await client.get("/health")).status_code == 200
        finally:
            release.set()
            response = await first
        assert response.status_code == 201
        assert (await client.post(path.format(urn=uuid4()), files=files, headers=headers)).status_code == 201


@pytest.mark.asyncio
async def test_dependency_failures_affect_readiness_only(tmp_path):
    """Verify that dependency failures affect readiness only.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    storage = AsyncMock()
    storage.ready.side_effect = [False, True, True]
    records = AsyncMock()
    records.ready.side_effect = [ConnectionError("offline"), True]
    app = Application(Settings(local_directory=tmp_path), storage=storage, records=records)
    async with running(app) as client:
        for _ in range(2):
            response = await client.get("/ready")
            assert response.status_code == 503
            assert response.json()["responseKey"] == "SERVICE_UNAVAILABLE"
            assert (await client.get("/health")).status_code == 200
        assert (await client.get("/ready")).status_code == 200


@pytest.mark.asyncio
async def test_shutdown_closes_remaining_clients_when_one_disconnect_fails(tmp_path, monkeypatch):
    """Verify that shutdown closes remaining clients when one disconnect fails.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    settings = Settings(
        local_directory=tmp_path,
        bucket="documents",
        database_url="postgresql://unused",
        mongo_url="mongodb://unused",
        rate_limit_url="redis://unused",
    )
    mongo = AsyncMock()
    mongo.disconnect.side_effect = RuntimeError("disconnect failed")
    postgres, storage, rate = AsyncMock(), AsyncMock(), AsyncMock()
    monkeypatch.setitem(UtilityFactory.options(), "mongo_database", Mock(return_value=mongo))
    monkeypatch.setattr("app.BlacklistRepository.list", AsyncMock(return_value=[]))
    monkeypatch.setitem(UtilityFactory.options(), "postgres_database", Mock(return_value=postgres))
    monkeypatch.setitem(UtilityFactory.options(), "storage_s3", Mock(return_value=storage))
    monkeypatch.setattr("app.Redis.from_url", Mock(return_value=rate))
    app = Application(settings)
    with pytest.raises(RuntimeError, match="disconnect failed"):
        async with app.router.lifespan_context(app):
            assert app.state.blacklist.ready
    mongo.disconnect.assert_awaited_once()
    postgres.disconnect.assert_awaited_once()
    storage.close.assert_awaited_once()
    rate.aclose.assert_awaited_once()


@pytest.mark.asyncio
async def test_rate_limit_exempts_probes_and_resets_after_window(tmp_path, monkeypatch):
    """Verify that rate limit exempts probes and resets after window.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    now = 100
    monkeypatch.setattr("middlewares.access.rate_limit.time", SimpleNamespace(monotonic=lambda: now))
    limit = RateLimitDTO(requests=1, window_seconds=60)
    app = Application(Settings(local_directory=tmp_path), rate_limit=limit)
    headers = credentials(app)
    async with running(app) as client:
        first = await client.get("/identity", headers=headers)
        assert first.status_code == 200
        assert first.headers["x-ratelimit-limit"] == "1"
        assert first.headers["x-ratelimit-remaining"] == "0"
        now += 12
        rejected = await client.get("/identity", headers=headers)
        assert rejected.status_code == 429
        assert rejected.headers["retry-after"] == "48"
        assert rejected.json()["responseKey"] == "TOO_MANY_REQUESTS"
        assert (await client.get("/ready")).status_code == 200
        assert (await client.get("/health")).status_code == 200
        now += 48
        assert (await client.get("/identity", headers=headers)).status_code == 200


@pytest.mark.asyncio
async def test_brotli_negotiation_through_complete_middleware_stack(tmp_path):
    """Verify that brotli negotiation through complete middleware stack.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path))
    payload = b"compressible text " * 512

    @app.get("/buffered")
    async def buffered():
        """Return buffered.

        Args:
            None.

        Returns:
            PlainTextResponse: Buffered result.

        Raises:
            None.
        """
        return PlainTextResponse(payload, headers={"etag": '"example"'})

    @app.get("/cookie")
    async def cookie():
        """Return cookie.

        Args:
            None.

        Returns:
            Any: Response returned to the caller.

        Raises:
            None.
        """
        response = PlainTextResponse(payload)
        response.set_cookie("session", "test")
        return response

    @app.get("/stream")
    async def stream():
        """Return stream.

        Args:
            None.

        Returns:
            StreamingResponse: Stream result.

        Raises:
            None.
        """

        async def chunks():
            """Return chunks.

            Args:
                None.

            Returns:
                Iterator: Values yielded during chunks.

            Raises:
                None.
            """
            yield payload
            yield payload

        return StreamingResponse(chunks(), media_type="text/plain")

    headers = {**credentials(app), "accept-encoding": "br"}
    async with running(app) as client:
        # Inspect wire bytes before httpx can automatically decompress the response.
        async with client.stream("GET", "/buffered", headers=headers) as response:
            assert response.status_code == 200
            assert response.headers["content-encoding"] == "br"
            assert response.headers["etag"] == 'W/"example"'
            assert "accept-encoding" in response.headers["vary"].lower()
            raw = b"".join([part async for part in response.aiter_raw()])
            assert int(response.headers["content-length"]) == len(raw) < len(payload)
            assert brotli.decompress(raw) == payload
        refused = await client.get("/buffered", headers={**headers, "accept-encoding": "br;q=0"})
        assert "content-encoding" not in refused.headers
        assert refused.content == payload
        cookie_response = await client.get("/cookie", headers=headers)
        assert "set-cookie" in cookie_response.headers
        assert "content-encoding" not in cookie_response.headers
        streamed = await client.get("/stream", headers=headers)
        assert "content-encoding" not in streamed.headers
        assert streamed.content == payload * 2


@pytest.mark.asyncio
async def test_unhandled_failure_preserves_correlation_and_redacts_logs(tmp_path):
    """Verify that unhandled failure preserves correlation and redacts logs.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    from startup import logger

    app = Application(Settings(local_directory=tmp_path))

    @app.get("/failure/{identifier}")
    async def fail(identifier: str):
        """Process fail.

        Args:
            identifier (str): Identifier.

        Returns:
            None.

        Raises:
            RuntimeError: Private details about identifier.
        """
        raise RuntimeError(f"private details about {identifier}")

    logs = []
    sink = logger.add(lambda message: logs.append(str(message)))
    try:
        async with running(app) as client:
            result = await client.get("/failure/sensitive-value", headers=credentials(app))
    finally:
        logger.remove(sink)
    assert result.status_code == 500
    urn = result.json()["transactionUrn"]
    assert urn and urn == result.headers["x-transaction-urn"]
    assert result.headers["x-content-type-options"] == "nosniff"
    combined = "".join(logs)
    assert urn in combined and "RuntimeError" in combined and "status=500" in combined
    assert "private details" not in combined + result.text
    assert "sensitive-value" not in combined + result.text


@pytest.mark.asyncio
async def test_shutdown_retries_owned_redis_clients_once(tmp_path, monkeypatch):
    """Verify that shutdown retries owned redis clients once.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    from redis.exceptions import TimeoutError as RedisTimeout

    cache, rate = AsyncMock(), AsyncMock()
    for client in (cache, rate):
        client.aclose.side_effect = [RedisTimeout(), None]
    clients = {"redis://cache": cache, "redis://rate": rate}
    monkeypatch.setattr("app.Redis.from_url", lambda url, **kw: clients[url])
    app = Application(
        Settings(local_directory=tmp_path, redis_url="redis://cache", rate_limit_url="redis://rate")
    )
    async with app.router.lifespan_context(app):
        cache.aclose.assert_not_awaited()
        rate.aclose.assert_not_awaited()
    assert cache.aclose.await_count == rate.aclose.await_count == 2


@pytest.mark.asyncio
async def test_persistent_redis_close_timeout_surfaces_after_cleanup(tmp_path, monkeypatch):
    """Verify that persistent redis close timeout surfaces after cleanup.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    from redis.exceptions import TimeoutError as RedisTimeout

    rate = AsyncMock()
    rate.aclose.side_effect = RedisTimeout()
    monkeypatch.setattr("app.Redis.from_url", Mock(return_value=rate))
    app = Application(Settings(local_directory=tmp_path, rate_limit_url="redis://rate"))
    cache_close = AsyncMock()
    monkeypatch.setattr(app.state.cache, "close", cache_close)
    with pytest.raises(RedisTimeout):
        async with app.router.lifespan_context(app):
            pass
    cache_close.assert_awaited_once()
    assert rate.aclose.await_count == 2
