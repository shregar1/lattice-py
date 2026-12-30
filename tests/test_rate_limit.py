"""Test rate limit behavior.

Run these cases with python -m pytest tests/test_rate_limit.py.

Class:
    None.

Method:
    verify_atomic_limits(redis=None) (None): Verify atomic limits.
    test_rejected_requests_do_not_charge_other_buckets() (None): Verify that rejected requests do not charge other buckets.
    test_one_cluster_slot_per_namespace_and_worker_fallback(monkeypatch) (None): Verify that one cluster slot per namespace and worker fallback.

Var:
    None.

Example:
    None.
"""

import httpx
import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from redis.cluster import key_slot
from redis.exceptions import RedisError
from starlette.datastructures import Headers
from starlette.responses import Response

from dtos.middleware.rate_limit import RateLimitDTO, RateLimitRuleDTO
from middlewares.access.rate_limit import RateLimitMiddleware


def _worker(redis=None, prefix="test:"):
    """Return worker.

    Args:
        redis (Any): Redis.
        prefix (str): Prefix.

    Returns:
        AsyncClient: Worker result.

    Raises:
        None.
    """
    global_limit = RateLimitDTO(requests=2, window_seconds=30)
    rule = RateLimitRuleDTO(
        name="shared",
        paths=("/limited",),
        limit=global_limit,
        account_limit=RateLimitDTO(requests=1, window_seconds=30),
    )
    limiter = RateLimitMiddleware(
        Response("ok"),
        limit=global_limit,
        rules=[rule, rule],
        client=redis,
        prefix=prefix,
        use_environment=False,
    )

    async def authenticated(scope, receive, send):
        """Process authenticated.

        Args:
            scope (Any): Context shared for this operation.
            receive (Callable): Callback that reads the next ASGI event.
            send (Callable): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        scope["state"] = {"user_urn": Headers(scope=scope)["x-test-user"]}
        await limiter(scope, receive, send)

    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=authenticated, root_path="/mount"),
        base_url="http://test/mount/",
    )


async def verify_atomic_limits(redis=None):
    """Verify atomic limits.

    Args:
        redis (Any): Redis.

    Returns:
        None.

    Raises:
        None.
    """
    async with _worker(redis, f"test:{uuid4().hex}:") as client:
        first = await client.get("/limited", headers={"x-test-user": "alice"})
        assert first.status_code == 200
        assert first.headers["x-ratelimit-limit"] == "1"
        rejected = await client.get("/limited", headers={"x-test-user": "alice"})
        assert rejected.status_code == 429
        assert 1 <= int(rejected.headers["retry-after"]) <= 30
        # Rejection by Alice's account limit must leave both IP quotas unchanged.
        second = await client.get("/limited", headers={"x-test-user": "bob"})
        assert second.status_code == 200
        assert (await client.get("/other", headers={"x-test-user": "charlie"})).status_code == 429


@pytest.mark.asyncio
async def test_rejected_requests_do_not_charge_other_buckets():
    """Verify that rejected requests do not charge other buckets.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    await verify_atomic_limits()


@pytest.mark.asyncio
async def test_one_cluster_slot_per_namespace_and_worker_fallback(monkeypatch):
    """Verify that one cluster slot per namespace and worker fallback.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    events = []
    monkeypatch.setattr("middlewares.access.rate_limit.increment", events.append)
    redis = AsyncMock()
    redis.eval.side_effect = [RedisError(), RedisError(), [[2, 30], [2, 30], [2, 30], [1, 30]]]
    async with _worker(redis, "staging:") as client:
        replies = [await client.get("/limited", headers={"x-test-user": "alice"}) for _ in range(3)]
    assert [response.status_code for response in replies] == [200, 429, 200]
    assert events == ["rate_limit_fallbacks", "rate_limit_fallbacks", "rate_limit_rejections"]
    assert redis.eval.await_count == 3
    _, count, *args = redis.eval.await_args.args
    keys = args[:count]
    assert count == len(set(keys)) == 4  # Global and deduplicated rule, each by IP and user.
    assert len({key_slot(key.encode()) for key in keys}) == 1
    assert all(
        key.startswith("staging:rate-limit:") and "alice" not in key and "127.0.0.1" not in key
        for key in keys
    )
