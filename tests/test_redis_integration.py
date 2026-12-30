"""Only runs against a disposable instance supplied via LATTICE_TEST_REDIS_URL.

Run these cases with python -m pytest tests/test_redis_integration.py.

Class:
    None.

Method:
    redis_clients() (Iterator): Return redis clients.
    test_rate_budget_is_shared_across_concurrent_workers(redis_clients) (None): Verify that rate budget is shared across concurrent workers.
    test_rejected_requests_do_not_charge_other_buckets(redis_clients) (None): Verify that rejected requests do not charge other buckets.
    test_mcp_workers_can_redeem_a_shared_code_exactly_once(redis_clients) (None): Verify that mcp workers can redeem a shared code exactly once.
    test_upload_claim_is_shared_across_workers_and_recovers(redis_clients) (None): Verify that upload claim is shared across workers and recovers.

Var:
    URL (Any): Named value for url.
    pytestmark (list): Pytestmark.

Example:
    None.
"""

import asyncio
import httpx
import os
import pytest
import pytest_asyncio
import time
from ipaddress import IPv6Address
from uuid import uuid4

from redis.asyncio import Redis
from starlette.responses import Response

from constants.layer.utility import Utility
from constants.middleware import MiddlewareHeader
from dependencies.utility import UtilityDependency
from dtos.middleware.rate_limit import RateLimitDTO
from middlewares.access.rate_limit import RateLimitMiddleware
from tests.test_rate_limit import verify_atomic_limits

URL = os.environ.get("LATTICE_TEST_REDIS_URL")
pytestmark = [pytest.mark.asyncio, pytest.mark.skipif(not URL, reason="No disposable Redis configured")]


@pytest_asyncio.fixture
async def redis_clients():
    """Return redis clients.

    Args:
        None.

    Returns:
        Iterator: Values yielded during redis clients.

    Raises:
        None.
    """
    assert URL
    async with Redis.from_url(URL) as first, Redis.from_url(URL) as second:
        assert await first.ping()
        assert await second.ping()
        yield first, second


async def test_rate_budget_is_shared_across_concurrent_workers(redis_clients):
    # A unique client address gives this test a private key. The middleware expires it.
    """Verify that rate budget is shared across concurrent workers.

    Args:
        redis_clients (Any): Test fixture for redis clients.

    Returns:
        None.

    Raises:
        None.
    """
    peer = (str(IPv6Address(uuid4().int)), 4321)
    limit = RateLimitDTO(requests=2, window_seconds=10.0)

    def worker(redis):
        """Return worker.

        Args:
            redis (Any): Redis.

        Returns:
            AsyncClient: Worker result.

        Raises:
            None.
        """
        app = RateLimitMiddleware(Response("ok"), limit=limit, rules=[], client=redis, use_environment=False)
        transport = httpx.ASGITransport(app=app, client=peer)
        return httpx.AsyncClient(transport=transport, base_url="http://test")

    async with worker(redis_clients[0]) as first, worker(redis_clients[1]) as second:
        requests = [client.get("/resource") for client in [first, second] * 3]
        replies = await asyncio.gather(*requests)
    assert sorted(reply.status_code for reply in replies) == [200, 200, 429, 429, 429, 429]
    accepted = [reply for reply in replies if reply.status_code == 200]
    assert sorted(reply.headers[MiddlewareHeader.RATE_LIMIT_REMAINING] for reply in accepted) == ["0", "1"]
    for reply in replies:
        if reply.status_code == 429:
            assert 1 <= int(reply.headers[MiddlewareHeader.RETRY_AFTER]) <= 10


async def test_rejected_requests_do_not_charge_other_buckets(redis_clients):
    """Verify that rejected requests do not charge other buckets.

    Args:
        redis_clients (Any): Test fixture for redis clients.

    Returns:
        None.

    Raises:
        None.
    """
    await verify_atomic_limits(redis_clients[0])


async def test_mcp_workers_can_redeem_a_shared_code_exactly_once(redis_clients):
    """Verify that mcp workers can redeem a shared code exactly once.

    Args:
        redis_clients (Any): Test fixture for redis clients.

    Returns:
        None.

    Raises:
        None.
    """
    pytest.importorskip("mcp")
    from mcp.server.auth.provider import AuthorizationParams, TokenError
    from mcp.shared.auth import OAuthClientInformationFull, OAuthToken

    from constants.mcp import MCP
    from dtos.mcp import MCPGrantDTO, MCPSettingDTO
    from mcp_server.auth import SignInProvider

    settings = MCPSettingDTO.model_construct(
        agent="TEST",
        agent_key=UtilityDependency(Utility.KEY).resolve().generate(),
        mcp_key=UtilityDependency(Utility.KEY).resolve().generate(),
        public_url="http://localhost:8100",
        backend_url="http://localhost:8000",
    )
    first, second = [SignInProvider(settings, code_redis=redis) for redis in redis_clients]
    redirect = "http://localhost:3333/return"
    client = OAuthClientInformationFull(
        client_id="test-client", redirect_uris=[redirect], token_endpoint_auth_method="none"
    )
    await first.register_client(client)
    peer_client = await second.get_client(client.client_id)
    assert peer_client is not None
    params = AuthorizationParams(
        state="example",
        scopes=[MCP.SCOPE],
        code_challenge="sample",
        redirect_uri=redirect,
        redirect_uri_provided_explicitly=True,
    )
    grant = MCPGrantDTO(
        access_token="test-token", user_urn="demo", user_type="ADMIN", expires_at=int(time.time()) + 300
    )
    code = await first.create_code(client.client_id, params, grant)
    a = await first.load_authorization_code(client, code)
    b = await second.load_authorization_code(peer_client, code)
    assert a == b and a is not None
    outcomes = await asyncio.gather(
        first.exchange_authorization_code(client, a),
        second.exchange_authorization_code(peer_client, b),
        return_exceptions=True,
    )
    (token,) = [result for result in outcomes if isinstance(result, OAuthToken)]
    (refusal,) = [result for result in outcomes if isinstance(result, TokenError)]
    assert refusal.error == "invalid_grant"
    assert (await second.load_access_token(token.access_token)).grant == grant
    assert await first.load_authorization_code(client, code) is None


async def test_upload_claim_is_shared_across_workers_and_recovers(redis_clients):
    """Verify that upload claim is shared across workers and recovers.

    Args:
        redis_clients (Any): Test fixture for redis clients.

    Returns:
        None.

    Raises:
        asyncio.CancelledError: The operation reports cancelled error.
    """
    from exceptions.app import ConflictException
    from utilities.document.claims import UploadClaims

    left, right = (UploadClaims(client) for client in redis_clients)
    key = uuid4().hex
    with pytest.raises(asyncio.CancelledError):
        async with left.hold(key):
            with pytest.raises(ConflictException):
                async with right.hold(key):
                    pytest.fail("duplicate entered scanner")
            raise asyncio.CancelledError
    async with right.hold(key):
        pass
