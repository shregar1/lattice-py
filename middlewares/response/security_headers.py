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
    >>> 'scope' in signature(SecurityHeadersMiddleware.__call__).parameters
    True
"""

from starlette.datastructures import MutableHeaders
from starlette.types import Message, Receive, Scope, Send

from constants.middleware import MiddlewareHeader
from middlewares.response.abstraction import IResponseMiddleware


class SecurityHeadersMiddleware(IResponseMiddleware):
    """Apply security headers policy to the request lifecycle.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.response.security_headers import SecurityHeadersMiddleware
        >>> from inspect import signature
        >>> 'scope' in signature(SecurityHeadersMiddleware.__call__).parameters
        True
    """

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Add response headers without buffering the response or creating another task.

        Args:
            scope (Scope): Request metadata.
            receive (Receive): Read an ASGI event.
            send (Send): Forward an ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def secure(message: Message) -> None:
            """Keep any stricter response headers already set by the application.

            Args:
                message (Message): Outgoing response event.

            Returns:
                None.

            Raises:
                None.
            """
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in MiddlewareHeader.SECURITY:
                    headers.setdefault(name, value)
                if scope.get("scheme") == "https":
                    headers.setdefault(*MiddlewareHeader.STRICT_TRANSPORT_SECURITY)
            await send(message)

        await self.app(scope, receive, secure)
