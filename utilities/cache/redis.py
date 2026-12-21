import json
from collections import OrderedDict
from time import monotonic
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError

from utilities.abstraction import IUtility
from utilities.env import first_env


class RedisUtility(IUtility):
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
        url = url or first_env("REDIS_URL")
        self.client = client or (
            Redis.from_url(url, decode_responses=True, socket_timeout=1, socket_connect_timeout=1)
            if url
            else None
        )
        # Used when Redis is not configured or is down. It is per process, not shared.
        self._memory: OrderedDict[str, tuple[str, float | None]] = OrderedDict()

    def _key(self, key: str) -> str:
        return f"{self.prefix}{key}"

    def _warn(self, exc: Exception) -> None:
        self.logger.warning("Redis unavailable, using process memory: {}", type(exc).__name__)

    def _memory_get(self, key: str) -> str | None:
        value, expires_at = self._memory.get(key, (None, None))
        if expires_at is not None and expires_at <= monotonic():
            self._memory.pop(key, None)
            return None
        return value

    def _memory_set(self, key: str, value: str, ttl_seconds: int | None) -> None:
        self._memory[key] = (value, monotonic() + ttl_seconds if ttl_seconds else None)
        self._memory.move_to_end(key)
        while len(self._memory) > self.MAX_FALLBACK_ENTRIES:
            self._memory.popitem(last=False)

    async def get(self, key: str) -> Any:
        key = self._key(key)
        if self.client is not None:
            try:
                value = await self.client.get(key)
                return None if value is None else json.loads(value)
            except RedisError as exc:
                self._warn(exc)
        value = self._memory_get(key)
        return None if value is None else json.loads(value)

    async def set(self, key: str, value: Any, ttl_seconds: int | None = 300, nx: bool = False) -> bool:
        key, payload = self._key(key), json.dumps(value)
        if self.client is not None:
            try:
                return bool(await self.client.set(key, payload, ex=ttl_seconds, nx=nx))
            except RedisError as exc:
                self._warn(exc)
        if nx and self._memory_get(key) is not None:
            return False
        self._memory_set(key, payload, ttl_seconds)
        return True

    async def getdel(self, key: str) -> Any:
        full_key = self._key(key)
        if self.client is not None:
            try:
                value = await self.client.getdel(full_key)
                return None if value is None else json.loads(value)
            except RedisError as exc:
                self._warn(exc)
        value = self._memory_get(full_key)
        self._memory.pop(full_key, None)
        return None if value is None else json.loads(value)

    async def expire(self, key: str, ttl_seconds: int) -> bool:
        key = self._key(key)
        if self.client is not None:
            try:
                return bool(await self.client.expire(key, ttl_seconds))
            except RedisError as exc:
                self._warn(exc)
        value = self._memory_get(key)
        if value is None:
            return False
        self._memory_set(key, value, ttl_seconds)
        return True

    async def increment(self, key: str) -> int:
        key = self._key(key)
        if self.client is not None:
            try:
                return int(await self.client.incr(key))
            except RedisError as exc:
                self._warn(exc)
        total = int(self._memory_get(key) or 0) + 1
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
            async for key in self.client.scan_iter(match=f"{prefix}*", count=500):
                deleted += await self.client.delete(key)
        except RedisError as exc:
            self._warn(exc)
        return deleted

    async def close(self) -> None:
        if self.client is not None:
            await self.client.aclose()

    @property
    def entity(self) -> str:
        return type(self).__name__
