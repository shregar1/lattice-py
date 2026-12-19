from typing import Any

from middlewares.abstraction import IMiddleware


class SecurityHeadersMiddleware(IMiddleware):
    async def dispatch(self, request: Any, call_next: Any) -> Any:
        response = await call_next(request)
        response.headers.setdefault("x-content-type-options", "nosniff")
        response.headers.setdefault("x-frame-options", "DENY")
        response.headers.setdefault("referrer-policy", "no-referrer")
        if request.url.scheme == "https":
            response.headers.setdefault("strict-transport-security", "max-age=31536000; includeSubDomains")
        return response

    @property
    def entity(self) -> str:
        return type(self).__name__
