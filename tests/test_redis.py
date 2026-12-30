"""Test redis behavior.

Run these cases with python -m pytest tests/test_redis.py.

Class:
    None.

Method:
    test_empty_url_explicitly_disables_configured_redis(monkeypatch) (None): Verify that empty url explicitly disables configured redis.
    test_fallback_increment_preserves_the_original_deadline(monkeypatch, outage) (None): Verify that fallback increment preserves the original deadline.
    test_immediate_expiry_does_not_create_a_permanent_entry(monkeypatch) (None): Verify that immediate expiry does not create a permanent entry.
    test_redis_recovery_invalidates_fallback_values(operation) (None): Verify that redis recovery invalidates fallback values.
    test_shared_coordination_does_not_fall_back_on_outage() (None): Verify that shared coordination does not fall back on outage.
    test_shutdown_preserves_cancellation(monkeypatch) (None): Verify that shutdown preserves cancellation.

Var:
    None.

Example:
    None.
"""

import pytest
from unittest.mock import AsyncMock

from redis.exceptions import RedisError

from utilities.cache.redis import RedisUtility


def test_empty_url_explicitly_disables_configured_redis(monkeypatch):
    """Verify that empty url explicitly disables configured redis.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("REDIS_URL", "redis://unused")
    assert RedisUtility(url="").client is None


@pytest.mark.asyncio
@pytest.mark.parametrize("outage", [False, True])
async def test_fallback_increment_preserves_the_original_deadline(monkeypatch, outage):
    """Verify that fallback increment preserves the original deadline.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        outage (Any): Test fixture for outage.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.delenv("REDIS_URL", raising=False)
    now = 100
    monkeypatch.setattr("utilities.cache.redis.monotonic", lambda: now)
    client = None
    if outage:
        client = AsyncMock()
        for method in (client.incr, client.set, client.get):
            method.side_effect = RedisError("unavailable")
    cache = RedisUtility(client=client)
    await cache.set("counter", 2, ttl_seconds=15)
    now += 8
    assert await cache.increment("counter") == 3
    now += 6
    assert await cache.increment("counter") == 4
    now += 1
    assert await cache.get("counter") is None
    assert await cache.increment("counter") == 1
    now += 600
    assert await cache.get("counter") == 1


@pytest.mark.asyncio
async def test_immediate_expiry_does_not_create_a_permanent_entry(monkeypatch):
    """Verify that immediate expiry does not create a permanent entry.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.delenv("REDIS_URL", raising=False)
    cache = RedisUtility()
    await cache.increment("counter")
    assert await cache.expire("counter", 0)
    assert await cache.get("counter") is None
    with pytest.raises(ValueError):
        await cache.set("counter", 1, ttl_seconds=0)


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["get", "set", "increment", "expire", "getdel"])
async def test_redis_recovery_invalidates_fallback_values(operation):
    """Verify that redis recovery invalidates fallback values.

    Args:
        operation (Any): Test fixture for operation.

    Returns:
        None.

    Raises:
        None.
    """
    client = AsyncMock()
    client.set.side_effect = [RedisError("offline"), True]
    client.get.side_effect = ['"new"', RedisError("offline")]
    client.getdel.return_value = '"new"'
    client.incr.return_value = 2
    cache = RedisUtility(client=client)
    await cache.set("key", "stale")
    if operation == "set":
        assert await cache.set("key", "new")
    elif operation == "expire":
        assert await cache.expire("key", 10)
    else:
        await getattr(cache, operation)("key")
    client.get.side_effect = RedisError("offline again")
    assert await cache.get("key") is None
    await cache.close()
    client.aclose.assert_not_awaited()


@pytest.mark.asyncio
async def test_shared_coordination_does_not_fall_back_on_outage():
    """Verify that shared coordination does not fall back on outage.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    client = AsyncMock()
    client.set.side_effect = client.getdel.side_effect = RedisError("offline")
    cache = RedisUtility(client=client)
    await cache.set("key", "local")
    with pytest.raises(RedisError):
        await cache.set("key", "lock", nx=True)
    with pytest.raises(RedisError):
        await cache.getdel("key")
    local = RedisUtility(url="")
    assert await local.set("key", "local", nx=True)
    assert not await local.set("key", "duplicate", nx=True)
    assert await local.getdel("key") == "local"
    assert await local.getdel("key") is None


@pytest.mark.asyncio
async def test_shutdown_preserves_cancellation(monkeypatch):
    """Verify that shutdown preserves cancellation.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    from asyncio import CancelledError

    client = AsyncMock()
    client.aclose.side_effect = CancelledError()
    monkeypatch.setattr("utilities.cache.redis.Redis.from_url", lambda *args, **kw: client)
    with pytest.raises(CancelledError):
        await RedisUtility(url="redis://cache").close()
    client.aclose.assert_awaited_once()
