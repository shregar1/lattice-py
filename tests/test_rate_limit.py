from unittest.mock import AsyncMock
from uuid import uuid4

import httpx
import pytest
from redis.cluster import key_slot
from redis.exceptions import RedisError
from starlette.datastructures import Headers
from starlette.responses import Response

from dtos.middleware.rate_limit import RateLimitDTO, RateLimitRuleDTO
from middlewares.access.rate_limit import RateLimitMiddleware


def _worker(redis=None, prefix="test:"):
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
        scope["state"] = {"user_urn": Headers(scope=scope)["x-test-user"]}
        await limiter(scope, receive, send)

    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=authenticated, root_path="/mount"),
        base_url="http://test/mount/",
    )


async def verify_atomic_limits(redis=None):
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
    await verify_atomic_limits()


@pytest.mark.asyncio
async def test_one_cluster_slot_per_namespace_and_worker_fallback(monkeypatch):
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
