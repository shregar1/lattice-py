"""Test check quotas behavior.

Run these cases with python -m pytest tests/test_check_quotas.py.

Class:
    None.

Method:
    test_probe_exercises_shared_debit_and_denial() (None): Verify that probe exercises shared debit and denial.
    test_release_rejects_redis_script_permission_error(monkeypatch) (None): Verify that release rejects redis script permission error.
    test_real_preflight_leaves_only_short_lived_keys(monkeypatch) (None): Verify that real preflight leaves only short lived keys.

Var:
    None.

Example:
    None.
"""

import os
import pytest
from unittest.mock import AsyncMock

from redis.asyncio import Redis
from redis.exceptions import ResponseError

from configurations.runtime import Settings
from middlewares.access.rate_limit import probe_shared_quota
from scripts.check_quotas import verify_quotas


@pytest.mark.asyncio
async def test_probe_exercises_shared_debit_and_denial():
    """Verify that probe exercises shared debit and denial.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    first, second = AsyncMock(), AsyncMock()
    first.eval.return_value = [[1, 30], [1, 30]]
    second.eval.return_value = [[0, 30], [0, 30]]
    await probe_shared_quota(first, second, "preflight:")
    script, count, key1, key2, *_ = first.eval.await_args.args
    assert "PEXPIRE" in script and "ZADD" in script and count == 2
    assert key1.startswith("preflight:rate-limit:") and key1 != key2
    assert second.eval.await_args.args[2:4] == (key1, key2)
    second.eval.return_value = first.eval.return_value
    with pytest.raises(RuntimeError, match="across clients"):
        await probe_shared_quota(first, second, "preflight:")
    assert first.eval.await_args.args[2] != key1


@pytest.mark.asyncio
async def test_release_rejects_redis_script_permission_error(monkeypatch):
    """Verify that release rejects redis script permission error.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.eval.side_effect = ResponseError("denied ZADD")
    monkeypatch.setattr(Redis, "from_url", lambda *args, **kwargs: client)
    with pytest.raises(RuntimeError, match="Shared quota preflight failed"):
        await verify_quotas(Settings(rate_limit_url="redis://example"))
    client.eval.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.skipif(not os.getenv("LATTICE_TEST_REDIS_URL"), reason="No disposable Redis configured")
async def test_real_preflight_leaves_only_short_lived_keys(monkeypatch):
    """Verify that real preflight leaves only short lived keys.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    from uuid import uuid4

    prefix = f"preflight:{uuid4()}:"
    monkeypatch.setenv("REDIS_PREFIX", prefix)
    url = os.environ["LATTICE_TEST_REDIS_URL"]
    await verify_quotas(Settings(rate_limit_url=url))
    async with Redis.from_url(url) as client:
        keys = [key async for key in client.scan_iter(match=f"{prefix}*")]
        assert len(keys) == 2
        for key in keys:
            assert 0 < await client.pttl(key) <= 30000
