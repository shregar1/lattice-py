from typing import Any

from constants.middleware import MiddlewareHeader
from middlewares.response.abstraction import IResponseMiddleware


class SecurityHeadersMiddleware(IResponseMiddleware):
    async def dispatch(self, request: Any, call_next: Any) -> Any:
        response = await call_next(request)
        for name, value in MiddlewareHeader.SECURITY:
            response.headers.setdefault(name, value)
        if request.url.scheme == "https":
            response.headers.setdefault(*MiddlewareHeader.STRICT_TRANSPORT_SECURITY)
        return response
