import hashlib
import time
from collections import OrderedDict
from typing import Any

from starlette.responses import Response

from constants.http import HTTPMethod
from constants.middleware import ConditionalCache, MiddlewareHeader
from middlewares.response.abstraction import IResponseMiddleware


class ConditionalCacheMiddleware(IResponseMiddleware):
    def __init__(
        self,
        app: Any,
        max_age: float = ConditionalCache.MAX_AGE_SECONDS,
        max_entries: int = ConditionalCache.MAX_ENTRIES,
        max_body_bytes: int = ConditionalCache.MAX_BODY_BYTES,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.max_age = max_age
        self.max_entries = max_entries
        self.max_body_bytes = max_body_bytes
        self._entries: OrderedDict[tuple[str, ...], tuple[float, bytes, dict[str, str]]] = OrderedDict()

    async def dispatch(self, request: Any, call_next: Any) -> Any:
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
        wanted = [
            tag.strip().removeprefix("W/") for tag in request.headers.get("if-none-match", "").split(",")
        ]
        if headers["etag"] in wanted or "*" in wanted:
            return Response(
                status_code=304, headers={name: headers[name] for name in ("etag", "cache-control")}
            )
        return Response(body, headers=headers)

    def _invalidate(self, path: str) -> None:
        path = path.rstrip("/")
        for key in list(self._entries):
            cached = key[0].rstrip("/")
            # Changing /items/7 clears /items, /items/7 and everything below it.
            if cached == path or path.startswith(f"{cached}/") or cached.startswith(f"{path}/"):
                self._entries.pop(key, None)

    @property
    def entity(self) -> str:
        return type(self).__name__
