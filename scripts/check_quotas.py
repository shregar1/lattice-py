"""Exercise the real shared quota store before admitting a release.

Import verify_quotas from scripts.check_quotas.

Class:
    None.

Method:
    verify_quotas(settings) (None): Verify quotas.

Var:
    None.

Example:
    >>> from scripts.check_quotas import verify_quotas
    >>> from inspect import signature
    >>> 'settings' in signature(verify_quotas).parameters
    True
"""

import asyncio

from redis.asyncio import Redis
from redis.exceptions import RedisError

from configurations.runtime import Settings
from middlewares.access.rate_limit import probe_shared_quota
from utilities.env import first_env


async def verify_quotas(settings: Settings) -> None:
    """Verify quotas.

    Args:
        settings (Settings): Runtime configuration for this component.

    Returns:
        None.

    Raises:
        RuntimeError: Shared quota preflight failed (type(exc). name).
    """

    def client() -> Redis:
        """Return client.

        Args:
            None.

        Returns:
            Redis: Client result.

        Raises:
            None.
        """
        return Redis.from_url(settings.rate_limit_url, socket_connect_timeout=2, socket_timeout=2)

    try:
        async with asyncio.timeout(8), client() as first, client() as second:
            await probe_shared_quota(first, second, first_env("REDIS_PREFIX", default="lattice:"))
    except (RedisError, TimeoutError) as exc:
        raise RuntimeError(f"Shared quota preflight failed ({type(exc).__name__})") from None
