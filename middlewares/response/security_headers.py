"""Apply security headers policy to the request lifecycle.

Import SecurityHeadersMiddleware from middlewares.response.security_headers. Install the middleware through the application middleware factory.

Class:
    SecurityHeadersMiddleware: Apply security headers policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.response.security_headers import SecurityHeadersMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(SecurityHeadersMiddleware.dispatch).parameters
    True
"""

from typing import Any

from constants.middleware import MiddlewareHeader
from middlewares.response.abstraction import IResponseMiddleware


class SecurityHeadersMiddleware(IResponseMiddleware):
    """Apply security headers policy to the request lifecycle.

    Attributes:
        None.

    Methods:
        dispatch(request, call_next) (Any): Dispatch security headers middleware.

    Example:
        >>> from middlewares.response.security_headers import SecurityHeadersMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(SecurityHeadersMiddleware.dispatch).parameters
        True
    """

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch security headers middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Response returned to the caller.

        Raises:
            None.
        """
        response = await call_next(request)
        for name, value in MiddlewareHeader.SECURITY:
            response.headers.setdefault(name, value)
        if request.url.scheme == "https":
            response.headers.setdefault(*MiddlewareHeader.STRICT_TRANSPORT_SECURITY)
        return response
