import fnmatch
import math
import time
from collections import OrderedDict, deque
from hashlib import sha256
from typing import Any
from uuid import uuid4

from redis.asyncio import Redis
from redis.exceptions import RedisError

from constants.middleware import MiddlewareHeader, RateLimit
from middlewares.abstraction import IMiddleware
from utilities.env import first_env
from utilities.request.client import client_ip
from utilities.response import error_response

# Sliding window log: one sorted-set entry per accepted request, scored in microseconds.
# Redis time is used so limits stay consistent across workers.
_CONSUME_SCRIPT = """
local clock = redis.call('TIME')
local now = tonumber(clock[1]) * 1000000 + tonumber(clock[2])
local rate = tonumber(ARGV[1])
local window = math.ceil(tonumber(ARGV[2]) * 1000000)
redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', string.format('%.0f', now - window))
local used = redis.call('ZCARD', KEYS[1])
local allowed = 0
if used < rate then
  allowed = 1
  used = used + 1
  redis.call('ZADD', KEYS[1], string.format('%.0f', now), ARGV[3])
  redis.call('PEXPIRE', KEYS[1], math.ceil(window / 1000))
end
local oldest = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
local reset = math.max(1, math.ceil(((tonumber(oldest[2]) or now) + window - now) / 1000000))
return {allowed, math.max(0, rate - used), reset}
"""


class RateLimitMiddleware(IMiddleware):
    def __init__(
        self,
        app: Any,
        limit: int = RateLimit.LIMIT,
        window_seconds: float = RateLimit.WINDOW_SECONDS,
        rules: dict[str, tuple[int, float]] | None = None,
        client: Redis | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.limit = limit
        self.window_seconds = window_seconds
        self.rules = RateLimit.RULES if rules is None else rules
        url = first_env("RATE_LIMIT_REDIS_URL", "REDIS_URL")
        self.client = client or (
            Redis.from_url(
                url,
                socket_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
                socket_connect_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
            )
            if url
            else None
        )
        self._buckets: OrderedDict[str, deque[float]] = OrderedDict()

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        callers = [f"ip:{client_ip(request)}"]
        # Present only when the authentication middleware runs before this one.
        user = getattr(request.state, "user_urn", None)
        if user:
            callers.append(f"user:{user}")
        budgets: list[tuple[str, int, float]] = [("api", self.limit, self.window_seconds)]
        budgets += [
            (pattern, limit, window)
            for pattern, (limit, window) in self.rules.items()
            if fnmatch.fnmatch(request.url.path, pattern)
        ]
        tightest: tuple[int, int, int] | None = None
        for name, limit, window in budgets:
            for caller in callers:
                allowed, remaining, reset = await self._check(f"{name}:{caller}", limit, window)
                if not allowed:
                    return error_response(
                        429,
                        "TOO_MANY_REQUESTS",
                        RateLimit.MESSAGE,
                        headers={**self._headers(limit, 0, reset), MiddlewareHeader.RETRY_AFTER: str(reset)},
                    )
                if tightest is None or remaining < tightest[1]:
                    tightest = (limit, remaining, reset)
        response = await call_next(request)
        response.headers.update(self._headers(*tightest))
        return response

    @staticmethod
    def _headers(limit: int, remaining: int, reset: int) -> dict[str, str]:
        return {
            MiddlewareHeader.RATE_LIMIT_LIMIT: str(limit),
            MiddlewareHeader.RATE_LIMIT_REMAINING: str(remaining),
            MiddlewareHeader.RATE_LIMIT_RESET: str(reset),
        }

    async def _check(self, key: str, limit: int, window: float) -> tuple[bool, int, int]:
        if self.client is not None:
            digest = sha256(key.encode()).hexdigest()
            try:
                allowed, remaining, reset = await self.client.eval(
                    _CONSUME_SCRIPT, 1, f"rate-limit:{limit}:{window}:{digest}", limit, window, uuid4().hex
                )
                return bool(allowed), int(remaining), int(reset)
            except RedisError:
                # Redis may be down. Keep enforcing the limit inside this process.
                pass
        return self._check_memory(f"{key}:{limit}:{window}", limit, window)

    def _check_memory(self, key: str, limit: int, window: float) -> tuple[bool, int, int]:
        now = time.monotonic()
        accepted = self._buckets.setdefault(key, deque())
        self._buckets.move_to_end(key)
        while accepted and accepted[0] <= now - window:
            accepted.popleft()
        allowed = len(accepted) < limit
        if allowed:
            accepted.append(now)
        while len(self._buckets) > RateLimit.MAX_BUCKETS:
            self._buckets.popitem(last=False)
        oldest = accepted[0] if accepted else now
        return allowed, max(0, limit - len(accepted)), max(1, math.ceil(oldest + window - now))

    @property
    def entity(self) -> str:
        return type(self).__name__
