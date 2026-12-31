"""Apply rate limit policy to the request lifecycle.

Import RateLimitMiddleware, probe_shared_quota from middlewares.access.rate_limit. Install the middleware through the application middleware factory.

Class:
    RateLimitMiddleware: Apply rate limit policy to the request lifecycle.

Method:
    probe_shared_quota(first, second, prefix) (None): Use independent clients and actual short-lived keys. Never fall back to worker memory.

Var:
    None.

Example:
    >>> from middlewares.access.rate_limit import RateLimitMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(RateLimitMiddleware.dispatch).parameters
    True
"""

import math
import time
from collections import OrderedDict, deque
from collections.abc import Sequence
from hashlib import sha256
from typing import Any, NamedTuple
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
from middlewares.access.abstraction import IAccessMiddleware
from utilities.env import first_env
from utilities.metrics import increment
from utilities.request.client import client_ip, route_path
from utilities.request.context import get_request_context
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket


class _Budget(NamedTuple):
    """Define budget behavior for NamedTuple.

    Attributes:
        identity (str): Principal associated with this request.
        requests (int): Requests.
        window_us (int): Window us.

    Methods:
        None.

    Example:
        None.
    """

    identity: str
    requests: int
    window_us: int


class _Window(NamedTuple):
    """Define window behavior for NamedTuple.

    Attributes:
        available (int): Available.
        reset (int): Reset.

    Methods:
        None.

    Example:
        None.
    """

    available: int  # Before charging this request.
    reset: int


# Redis runs both passes atomically. ARGV holds a unique request ID, then
# (capacity, window in microseconds) pairs in the same order as KEYS.
_CONSUME_SCRIPT = """
local clock = redis.call('TIME')
local now = tonumber(clock[1]) * 1000000 + tonumber(clock[2])
local allowed = true
local windows = {}
for i, key in ipairs(KEYS) do
  local capacity = tonumber(ARGV[2*i])
  local window = tonumber(ARGV[2*i+1])
  redis.call('ZREMRANGEBYSCORE', key, '-inf', string.format('%.0f', now - window))
  local used = redis.call('ZCARD', key)
  if used >= capacity then allowed = false end
  local first = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
  local reset = math.max(1, math.ceil(((tonumber(first[2]) or now) + window - now) / 1000000))
  windows[i] = {math.max(0, capacity - used), reset}
end
if allowed then
  for i, key in ipairs(KEYS) do
    redis.call('ZADD', key, string.format('%.0f', now), ARGV[1])
    redis.call('PEXPIRE', key, math.ceil(tonumber(ARGV[2*i+1]) / 1000))
  end
end
return windows
"""


def _quota_prefix(prefix: str) -> str:
    # A user's quota spans IPs and an IP's quota spans users. Keep all keys in one slot.
    """Return quota prefix.

    Args:
        prefix (str): Prefix.

    Returns:
        str: Quota prefix result.

    Raises:
        None.
    """
    slot = sha256(prefix.encode()).hexdigest()[:16]
    return f"{prefix}rate-limit:{{{slot}}}:"


async def _shared_windows(client: Redis, prefix: str, budgets: tuple[_Budget, ...]) -> list[_Window]:
    """Return shared windows.

    Args:
        client (Redis): Client used to communicate with the underlying service.
        prefix (str): Prefix.
        budgets (tuple[_Budget, ...]): Budgets.

    Returns:
        list[_Window]: Shared windows result.

    Raises:
        None.
    """
    keys = [
        f"{prefix}{limit}:{window}:{sha256(identity.encode()).hexdigest()}"
        for identity, limit, window in budgets
    ]
    args = [value for item in budgets for value in (item.requests, item.window_us)]
    result = await client.eval(_CONSUME_SCRIPT, len(keys), *keys, uuid4().hex, *args)
    return [_Window(int(available), int(reset)) for available, reset in result]


async def probe_shared_quota(first: Redis, second: Redis, prefix: str) -> None:
    """Use independent clients and actual short-lived keys. Never fall back to worker memory.

    Args:
        first (Redis): First.
        second (Redis): Second.
        prefix (str): Prefix.

    Returns:
        None.

    Raises:
        RuntimeError: Redis did not enforce shared quota across clients.
    """
    nonce = uuid4().hex
    budgets = tuple(_Budget(f"probe:{kind}:{nonce}", 1, 30_000_000) for kind in ("ip", "user"))
    for client, expected in ((first, 1), (second, 0)):
        windows = await _shared_windows(client, _quota_prefix(prefix), budgets)
        if len(windows) != len(budgets) or any(w.available != expected or w.reset < 1 for w in windows):
            raise RuntimeError("Redis did not enforce shared quota across clients")


class RateLimitMiddleware(IAccessMiddleware):
    """Apply rate limit policy to the request lifecycle.

    Attributes:
        limit (RateLimitDTO): Upper bound enforced by the operation.
        rules (tuple): Rules.
        client (bool): Client used to communicate with the underlying service.

    Methods:
        dispatch(request, call_next) (Any): Dispatch rate limit middleware.

    Example:
        >>> from middlewares.access.rate_limit import RateLimitMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(RateLimitMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        limit: RateLimitDTO = RateLimit.GLOBAL,
        rules: Sequence[RateLimitRuleDTO] | None = None,
        client: Redis | None = None,
        use_environment: bool = True,
        prefix: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize RateLimitMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            limit (RateLimitDTO): Upper bound enforced by the operation.
            rules (Sequence[RateLimitRuleDTO] | None): Rules.
            client (Redis | None): Client used to communicate with the underlying service.
            use_environment (bool): Use environment.
            prefix (str | None): Prefix.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.limit = limit
        self.rules = tuple(RateLimit.RULES if rules is None else rules)
        url = first_env("RATE_LIMIT_REDIS_URL", "REDIS_URL") if use_environment else None
        self.client = client or (
            Redis.from_url(
                url,
                socket_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
                socket_connect_timeout=RateLimit.REDIS_TIMEOUT_SECONDS,
            )
            if url
            else None
        )
        if prefix is None:
            prefix = first_env("REDIS_PREFIX") if use_environment else None
        prefix = prefix or "lattice:"
        self._prefix = _quota_prefix(prefix)
        self._fallback = False
        self._buckets: OrderedDict[_Budget, deque[float]] = OrderedDict()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply rate limit to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] == "http" and route_path(scope) in {"/health", "/ready"}:
            await self.app(scope, receive, send)
            return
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
        """Dispatch rate limit middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for RateLimitMiddleware.

        Raises:
            None.
        """
        refusal, headers = await self._consume(request, request.method)
        if refusal is not None:
            return refusal
        response = await call_next(request)
        response.headers.update(headers)
        return response

    async def _consume(self, request: HTTPConnection, method: str) -> tuple[Response | None, dict[str, str]]:
        """Consume rate limit middleware.

        Args:
            request (HTTPConnection): Incoming request and its scoped state.
            method (str): HTTP verb for the operation.

        Returns:
            tuple[Response | None, dict[str, str]]: Consume result for RateLimitMiddleware.

        Raises:
            None.
        """
        ip = client_ip(request)
        user = getattr(request.state, "user_urn", None)
        # The MCP server shares one address across authenticated users.
        shares_ip = bool(user) and get_request_context(Context.AGENT) is not None
        budgets: dict[_Budget, None] = {}

        def add(identity: str, limit: RateLimitDTO) -> None:
            # Overlapping rules with the same name and limits charge once.
            """Add rate limit.

            Args:
                identity (str): Principal associated with this request.
                limit (RateLimitDTO): Upper bound enforced by the operation.

            Returns:
                None.

            Raises:
                None.
            """
            budgets[_Budget(identity, limit.requests, math.ceil(limit.window_seconds * 1_000_000))] = None

        def budget(name: str, limit: RateLimitDTO, account_limit: RateLimitDTO | None = None) -> None:
            """Process budget.

            Args:
                name (str): Name that identifies the requested item.
                limit (RateLimitDTO): Upper bound enforced by the operation.
                account_limit (RateLimitDTO | None): Account limit.

            Returns:
                None.

            Raises:
                None.
            """
            if not shares_ip:
                add(f"{name}:ip:{ip}", limit)
            if user:
                add(f"{name}:user:{user}", account_limit or limit)

        budget("api", self.limit)
        path = route_path(request.scope)
        for rule in self.rules:
            if rule.matches(method, path):
                budget(rule.name, rule.limit, rule.account_limit)

        windows = await self._check(tuple(budgets))
        # Wait until every exhausted bucket will permit a retry.
        tightest, window = min(
            zip(budgets, windows, strict=True), key=lambda item: (item[1].available, -item[1].reset)
        )
        headers = {
            MiddlewareHeader.RATE_LIMIT_LIMIT: str(tightest.requests),
            MiddlewareHeader.RATE_LIMIT_REMAINING: str(max(0, window.available - 1)),
            MiddlewareHeader.RATE_LIMIT_RESET: str(window.reset),
        }
        if window.available:
            return None, headers
        increment("rate_limit_rejections")
        headers[MiddlewareHeader.RETRY_AFTER] = str(window.reset)
        return error_response(
            HTTPStatus.TOO_MANY_REQUESTS, ExceptionKey.TOO_MANY_REQUESTS, RateLimit.MESSAGE, headers=headers
        ), headers

    async def _check(self, budgets: tuple[_Budget, ...]) -> list[_Window]:
        """Check rate limit middleware.

        Args:
            budgets (tuple[_Budget, ...]): Budgets.

        Returns:
            list[_Window]: Check result for RateLimitMiddleware.

        Raises:
            None.
        """
        if self.client is not None:
            try:
                windows = await _shared_windows(self.client, self._prefix, budgets)
            except RedisError as exc:
                increment("rate_limit_fallbacks")
                if not self._fallback:
                    self.logger.warning(f"Rate limits switched to worker memory ({type(exc).__name__})")
                    self._fallback = True
            else:
                if self._fallback:
                    self.logger.info("Rate limits switched back to Redis")
                    self._fallback = False
                return windows
        return self._check_memory(budgets)

    def _check_memory(self, budgets: tuple[_Budget, ...]) -> list[_Window]:
        # No await between checking the entire batch and charging it.
        """Check memory.

        Args:
            budgets (tuple[_Budget, ...]): Budgets.

        Returns:
            list[_Window]: Windows returned to the caller.

        Raises:
            None.
        """
        now = time.monotonic()
        windows = []
        for budget in budgets:
            window = budget.window_us / 1_000_000
            accepted = self._buckets.get(budget)
            while accepted and accepted[0] <= now - window:
                accepted.popleft()
            available = budget.requests - (len(accepted) if accepted else 0)
            oldest = accepted[0] if accepted else now
            windows.append(_Window(available, max(1, math.ceil(oldest + window - now))))
        if all(window.available > 0 for window in windows):
            for budget in budgets:
                self._buckets.setdefault(budget, deque()).append(now)
                self._buckets.move_to_end(budget)
            while len(self._buckets) > RateLimit.MAX_BUCKETS:
                self._buckets.popitem(last=False)
        return windows
