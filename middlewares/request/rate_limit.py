import math
import time
from collections import OrderedDict, deque
from collections.abc import Sequence
from hashlib import sha256
from typing import Any
from uuid import uuid4

from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.requests import HTTPConnection
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.context import Context
from constants.exception import ExceptionKey
from constants.http import HTTPMethod, HTTPStatus
from constants.middleware import MiddlewareHeader, RateLimit
from dtos.middleware.rate_limit import RateLimitDTO, RateLimitRuleDTO
from middlewares.abstraction import IMiddleware
from utilities.env import first_env
from utilities.request.client import client_ip
from utilities.request.context import get_request_context
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket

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
        limit: RateLimitDTO = RateLimit.GLOBAL,
        rules: Sequence[RateLimitRuleDTO] | None = None,
        client: Redis | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.limit = limit
        self.rules = tuple(RateLimit.RULES if rules is None else rules)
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

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket":
            await super().__call__(scope, receive, send)
            return
        # Counts connections. WebSocketMessageMiddleware counts the messages.
        refusal, _ = await self._consume(HTTPConnection(scope), HTTPMethod.WEBSOCKET)
        if refusal is not None:
            await refuse_websocket(refusal, scope, receive, send)
            return
        await self.app(scope, receive, send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        refusal, headers = await self._consume(request, request.method)
        if refusal is not None:
            return refusal
        response = await call_next(request)
        response.headers.update(headers)
        return response

    async def _consume(self, request: HTTPConnection, method: str) -> tuple[Response | None, dict[str, str]]:
        ip = client_ip(request)
        # Present only when the authentication middleware runs before this one.
        user = getattr(request.state, "user_urn", None)
        # Everyone who uses an agent calls from the MCP server's address, so a signed-in agent
        # call is counted for its user, once AgentAccessMiddleware has checked the agent's keys.
        shares_ip = bool(user) and get_request_context(Context.AGENT) is not None
        budgets: list[tuple[str, RateLimitDTO]] = []

        def budget(name: str, limit: RateLimitDTO, account_limit: RateLimitDTO | None = None) -> None:
            if not shares_ip:
                budgets.append((f"{name}:ip:{ip}", limit))
            if user:
                budgets.append((f"{name}:user:{user}", account_limit or limit))

        budget("api", self.limit)
        for rule in self.rules:
            if rule.matches(method, request.url.path):
                budget(rule.name, rule.limit, rule.account_limit)
        tightest: tuple[int, int, int] | None = None
        for key, limit in budgets:
            allowed, remaining, reset = await self._check(key, limit.requests, limit.window_seconds)
            if not allowed:
                headers = {
                    **self._headers(limit.requests, 0, reset),
                    MiddlewareHeader.RETRY_AFTER: str(reset),
                }
                return error_response(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    ExceptionKey.TOO_MANY_REQUESTS,
                    RateLimit.MESSAGE,
                    headers=headers,
                ), headers
            if tightest is None or remaining < tightest[1]:
                tightest = (limit.requests, remaining, reset)
        return None, self._headers(*tightest)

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
