"""Apply conditional cache policy to the request lifecycle.

Import ConditionalCacheMiddleware from middlewares.response.cache. Install the middleware through the application middleware factory.

Class:
    ConditionalCacheMiddleware: Apply conditional cache policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.response.cache import ConditionalCacheMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(ConditionalCacheMiddleware.dispatch).parameters
    True
"""

import hashlib
import time
from collections import OrderedDict
from typing import Any

from starlette.responses import Response

from constants.http import HTTPMethod
from constants.middleware import ConditionalCache, MiddlewareHeader
from middlewares.response.abstraction import IResponseMiddleware


class ConditionalCacheMiddleware(IResponseMiddleware):
    """Apply conditional cache policy to the request lifecycle.

    Attributes:
        max_age (float): Max age.
        max_entries (int): Max entries.
        max_body_bytes (int): Max body bytes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        dispatch(request, call_next) (Any): Dispatch conditional cache middleware.

    Example:
        >>> from middlewares.response.cache import ConditionalCacheMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(ConditionalCacheMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        max_age: float = ConditionalCache.MAX_AGE_SECONDS,
        max_entries: int = ConditionalCache.MAX_ENTRIES,
        max_body_bytes: int = ConditionalCache.MAX_BODY_BYTES,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize ConditionalCacheMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            max_age (float): Max age.
            max_entries (int): Max entries.
            max_body_bytes (int): Max body bytes.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.max_age = max_age
        self.max_entries = max_entries
        self.max_body_bytes = max_body_bytes
        self._entries: OrderedDict[tuple[str, ...], tuple[float, bytes, dict[str, str]]] = OrderedDict()

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch conditional cache middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for ConditionalCacheMiddleware.

        Raises:
            None.
        """
        if request.method not in {HTTPMethod.GET, HTTPMethod.HEAD, HTTPMethod.OPTIONS}:
            response = await call_next(request)
            self._invalidate(request.url.path)
            return response
        # Signed-in responses are never stored or shared.
        if request.method != HTTPMethod.GET or any(
            name in request.headers for name in ConditionalCache.PRIVATE_HEADERS
        ):
            return await call_next(request)
        key = (
            request.url.path,
            request.url.query,
            *(request.headers.get(name, "") for name in ConditionalCache.VARY_HEADERS),
        )
        entry = self._entries.get(key)
        if entry is not None and time.monotonic() - entry[0] < self.max_age:
            return self._respond(request, entry[1], {**entry[2], MiddlewareHeader.CACHE: "HIT"})
        response = await call_next(request)
        if not self._cacheable(response):
            return response
        body = b"".join([chunk async for chunk in response.body_iterator])
        headers = {
            name: value
            for name, value in response.headers.items()
            if name not in {"content-length", "etag"} and not name.startswith("x-")
        }
        headers["etag"] = f'"{hashlib.sha256(body).hexdigest()[:32]}"'
        headers.setdefault("cache-control", "no-cache")
        self._entries[key] = (time.monotonic(), body, headers)
        self._entries.move_to_end(key)
        while len(self._entries) > self.max_entries:
            self._entries.popitem(last=False)
        return self._respond(request, body, headers)

    def _cacheable(self, response: Any) -> bool:
        """Return cacheable for ConditionalCacheMiddleware.

        Args:
            response (Any): Response sent to the caller.

        Returns:
            bool: Whether the cacheable check succeeds.

        Raises:
            None.
        """
        control = response.headers.get("cache-control", "")
        length = response.headers.get("content-length", "")
        # A missing length means a streamed response, which must not be buffered.
        return (
            response.status_code == 200
            and length.isdigit()
            and int(length) <= self.max_body_bytes
            and "set-cookie" not in response.headers
            and "no-store" not in control
            and "private" not in control
        )

    @staticmethod
    def _respond(request: Any, body: bytes, headers: dict[str, str]) -> Response:
        """Respond conditional cache middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            body (bytes): Payload supplied by the caller.
            headers (dict[str, str]): Header values for the exchange.

        Returns:
            Response: Respond result for ConditionalCacheMiddleware.

        Raises:
            None.
        """
        wanted = [
            tag.strip().removeprefix("W/") for tag in request.headers.get("if-none-match", "").split(",")
        ]
        if headers["etag"] in wanted or "*" in wanted:
            return Response(
                status_code=304, headers={name: headers[name] for name in ("etag", "cache-control")}
            )
        return Response(body, headers=headers)

    def _invalidate(self, path: str) -> None:
        """Invalidate conditional cache middleware.

        Args:
            path (str): Location of the target resource.

        Returns:
            None.

        Raises:
            None.
        """
        path = path.rstrip("/")
        for key in list(self._entries):
            cached = key[0].rstrip("/")
            # Changing /items/7 clears /items, /items/7 and everything below it.
            if cached == path or path.startswith(f"{cached}/") or cached.startswith(f"{path}/"):
                self._entries.pop(key, None)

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
