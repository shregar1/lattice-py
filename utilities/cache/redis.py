import json
import logging
from collections import OrderedDict
from time import monotonic
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError
from redis.exceptions import TimeoutError as RedisTimeout

from utilities.cache.abstraction import ICacheUtility
from utilities.env import first_env


async def close_redis(client: Redis) -> None:
    """Retry only teardown. Redis also uses the short connect timeout for socket close."""
    try:
        await client.aclose()
    except RedisTimeout:
        logging.getLogger(__name__).warning("Redis close timed out, retrying once")
        await client.aclose()


class RedisUtility(ICacheUtility):
    MAX_FALLBACK_ENTRIES: int = 512

    def __init__(
        self,
        url: str | None = None,
        prefix: str | None = None,
        client: Redis | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.prefix = prefix or first_env("REDIS_PREFIX", default="lattice:")
        if url is None:
            url = first_env("REDIS_URL")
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
        return f"{self.prefix}{key}"

    def _warn(self, exc: Exception) -> None:
        self.logger.warning(f"Redis unavailable, using process memory ({type(exc).__name__})")

    def _memory_get(self, key: str) -> str | None:
        value, expires_at = self._memory.get(key, (None, None))
        if expires_at is not None and expires_at <= monotonic():
            self._memory.pop(key, None)
            return None
        return value

    def _memory_set(self, key: str, value: str, ttl_seconds: int | None) -> None:
        self._memory[key] = (value, monotonic() + ttl_seconds if ttl_seconds is not None else None)
        self._memory.move_to_end(key)
        while len(self._memory) > self.MAX_FALLBACK_ENTRIES:
            self._memory.popitem(last=False)

    async def get(self, key: str) -> Any:
        key = self._key(key)
        if self.client is not None:
            try:
                value = await self.client.get(key)
                self._memory.pop(key, None)
                return None if value is None else json.loads(value)
            except RedisError as exc:
                self._warn(exc)
        value = self._memory_get(key)
        return None if value is None else json.loads(value)

    async def set(self, key: str, value: Any, ttl_seconds: int | None = 300, nx: bool = False) -> bool:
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
        key = self._key(key)
        self._memory.pop(key, None)
        if self.client is not None:
            try:
                await self.client.delete(key)
            except RedisError as exc:
                self._warn(exc)

    async def delete_prefix(self, prefix: str) -> int:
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
        if self.client is not None and self._owns_client:
            await close_redis(self.client)

    @property
    def entity(self) -> str:
        return type(self).__name__
