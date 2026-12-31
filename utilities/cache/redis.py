"""Provide reusable redis operations.

Import RedisUtility, close_redis from utilities.cache.redis.

Class:
    RedisUtility: Provide reusable redis operations.

Method:
    close_redis(client) (None): Retry only teardown. Redis also uses the short connect timeout for socket close.

Var:
    None.

Example:
    >>> from utilities.cache.redis import RedisUtility
    >>> hasattr(RedisUtility, "MAX_FALLBACK_ENTRIES")
    True
"""

import json
import logging
from collections import OrderedDict
from time import monotonic
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import RedisError
from redis.exceptions import TimeoutError as RedisTimeout

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.cache.abstraction import ICacheUtility
from utilities.env import first_env


async def close_redis(client: Redis) -> None:
    """Retry only teardown. Redis also uses the short connect timeout for socket close.

    Args:
        client (Redis): Client used to communicate with the underlying service.

    Returns:
        None.

    Raises:
        None.
    """
    try:
        await client.aclose()
    except RedisTimeout:
        logging.getLogger(__name__).warning("Redis close timed out, retrying once")
        await client.aclose()


class RedisUtility(ICacheUtility):
    """Provide reusable redis operations.

    Attributes:
        MAX_FALLBACK_ENTRIES (int): Named value for max fallback entries.
        prefix (bool): Prefix.
        client (Any): Client used to communicate with the underlying service.
        entity (str): Name used to identify the component within its layer.

    Methods:
        get(key) (Any): Get redis utility.
        set(key, value, ttl_seconds=300, nx=False) (bool): Set redis utility.
        getdel(key) (Any): Return getdel for RedisUtility.
        expire(key, ttl_seconds) (bool): Expire redis utility.
        increment(key) (int): Increment redis utility.
        delete(key) (None): Delete redis utility.
        delete_prefix(prefix) (int): Delete prefix.
        close() (None): Close redis utility.

    Example:
        >>> from utilities.cache.redis import RedisUtility
        >>> hasattr(RedisUtility, "MAX_FALLBACK_ENTRIES")
        True
    """

    MAX_FALLBACK_ENTRIES: int = 512

    def __init__(
        self,
        url: str | None = None,
        prefix: str | None = None,
        client: Redis | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize RedisUtility.

        Args:
            url (str | None): Destination or resource address.
            prefix (str | None): Prefix.
            client (Redis | None): Client used to communicate with the underlying service.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.prefix = prefix or first_env("REDIS_PREFIX", default="lattice:")
        if url is None:
            url = first_env("REDIS_URL")
        self._reads = UtilityDependency(Utility.RESILIENT_READ).resolve()
        self._owns_client = client is None
        self.client = (
            client
            if client is not None
            else (
                Redis.from_url(url, decode_responses=True, socket_timeout=1, socket_connect_timeout=1)
                if url
                else None
            )
        )
        # Local to the instance. Share it across requests through the application's lifespan.
        self._memory: OrderedDict[str, tuple[str, float | None]] = OrderedDict()

    def _key(self, key: str) -> str:
        """Return key for RedisUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str: Key result for RedisUtility.

        Raises:
            None.
        """
        return f"{self.prefix}{key}"

    def _warn(self, exc: Exception) -> None:
        """Warn redis utility.

        Args:
            exc (Exception): Exception being handled.

        Returns:
            None.

        Raises:
            None.
        """
        self.logger.warning(f"Redis unavailable, using process memory ({type(exc).__name__})")

    def _memory_get(self, key: str) -> str | None:
        """Return memory get for RedisUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str | None: Memory get result for RedisUtility.

        Raises:
            None.
        """
        value, expires_at = self._memory.get(key, (None, None))
        if expires_at is not None and expires_at <= monotonic():
            self._memory.pop(key, None)
            return None
        return value

    def _memory_set(self, key: str, value: str, ttl_seconds: int | None) -> None:
        """Process memory set for RedisUtility.

        Args:
            key (str): Lookup key for the requested entry.
            value (str): Value to process.
            ttl_seconds (int | None): Ttl seconds.

        Returns:
            None.

        Raises:
            None.
        """
        self._memory[key] = (value, monotonic() + ttl_seconds if ttl_seconds is not None else None)
        self._memory.move_to_end(key)
        while len(self._memory) > self.MAX_FALLBACK_ENTRIES:
            self._memory.popitem(last=False)

    async def get(self, key: str) -> Any:
        """Get redis utility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            Any: Get result for RedisUtility.

        Raises:
            None.
        """
        key = self._key(key)
        if self.client is not None:
            try:
                value = await self._reads.read(
                    lambda: self.client.get(key), (RedisConnectionError, RedisTimeout)
                )
                self._memory.pop(key, None)
                return None if value is None else json.loads(value)
            except (RedisError, ConnectionError, TimeoutError) as exc:
                self._warn(exc)
        value = self._memory_get(key)
        return None if value is None else json.loads(value)

    async def set(self, key: str, value: Any, ttl_seconds: int | None = 300, nx: bool = False) -> bool:
        """Set redis utility.

        Args:
            key (str): Lookup key for the requested entry.
            value (Any): Value to process.
            ttl_seconds (int | None): Ttl seconds.
            nx (bool): Nx.

        Returns:
            bool: Whether the set check succeeds.

        Raises:
            ValueError: Ttl_seconds must be positive or None.
        """
        if ttl_seconds is not None and ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive or None")
        key, payload = self._key(key), json.dumps(value)
        if self.client is not None:
            try:
                stored = await self.client.set(key, payload, ex=ttl_seconds, nx=nx)
                self._memory.pop(key, None)
                return bool(stored)
            except RedisError as exc:
                if nx:
                    # Never claim a shared lock in private worker memory.
                    raise
                self._warn(exc)
        if nx and self._memory_get(key) is not None:
            return False
        self._memory_set(key, payload, ttl_seconds)
        return True

    async def getdel(self, key: str) -> Any:
        """Return getdel for RedisUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            Any: Getdel result for RedisUtility.

        Raises:
            None.
        """
        full_key = self._key(key)
        if self.client is not None:
            # An ambiguous consume must not be retried against a local copy.
            value = await self.client.getdel(full_key)
            self._memory.pop(full_key, None)
            return None if value is None else json.loads(value)
        value = self._memory_get(full_key)
        self._memory.pop(full_key, None)
        return None if value is None else json.loads(value)

    async def expire(self, key: str, ttl_seconds: int) -> bool:
        """Expire redis utility.

        Args:
            key (str): Lookup key for the requested entry.
            ttl_seconds (int): Ttl seconds.

        Returns:
            bool: Whether the expire check succeeds.

        Raises:
            None.
        """
        key = self._key(key)
        if self.client is not None:
            try:
                changed = await self.client.expire(key, ttl_seconds)
                self._memory.pop(key, None)
                return bool(changed)
            except RedisError as exc:
                self._warn(exc)
        value = self._memory_get(key)
        if value is None:
            return False
        if ttl_seconds <= 0:
            self._memory.pop(key)
        else:
            self._memory_set(key, value, ttl_seconds)
        return True

    async def increment(self, key: str) -> int:
        """Increment redis utility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            int: Increment result for RedisUtility.

        Raises:
            None.
        """
        key = self._key(key)
        if self.client is not None:
            try:
                total = await self.client.incr(key)
                self._memory.pop(key, None)
                return int(total)
            except RedisError as exc:
                self._warn(exc)
        total = int(self._memory_get(key) or 0) + 1
        # INCR preserves a key's absolute deadline, even across repeated increments.
        if key in self._memory:
            self._memory[key] = (str(total), self._memory[key][1])
            self._memory.move_to_end(key)
        else:
            self._memory_set(key, str(total), None)
        return total

    async def delete(self, key: str) -> None:
        """Delete redis utility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            None.
        """
        key = self._key(key)
        self._memory.pop(key, None)
        if self.client is not None:
            try:
                await self.client.delete(key)
            except RedisError as exc:
                self._warn(exc)

    async def delete_prefix(self, prefix: str) -> int:
        """Delete prefix.

        Args:
            prefix (str): Prefix.

        Returns:
            int: Delete prefix result for RedisUtility.

        Raises:
            None.
        """
        prefix = self._key(prefix)
        local = [key for key in self._memory if key.startswith(prefix)]
        for key in local:
            self._memory.pop(key, None)
        if self.client is None:
            return len(local)
        deleted = 0
        try:
            literal = "".join("\\" + char if char in "*?[]\\" else char for char in prefix)
            async for key in self.client.scan_iter(match=f"{literal}*", count=500):
                deleted += await self.client.delete(key)
        except RedisError as exc:
            self._warn(exc)
        return deleted

    async def close(self) -> None:
        """Close redis utility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self.client is not None and self._owns_client:
            await close_redis(self.client)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
