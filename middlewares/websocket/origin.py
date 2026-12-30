"""Apply web socket origin policy to the request lifecycle.

Import WebSocketOriginMiddleware from middlewares.websocket.origin. Install the middleware through the application middleware factory.

Class:
    WebSocketOriginMiddleware: Apply web socket origin policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.websocket.origin import WebSocketOriginMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(WebSocketOriginMiddleware).parameters
    True
"""

from collections.abc import Sequence
from typing import Any
from urllib.parse import urlsplit

from starlette.requests import HTTPConnection
from starlette.types import ASGIApp, Receive, Scope, Send

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from middlewares.websocket.abstraction import IWebsocketMiddleware
from utilities.env import first_env
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket


class WebSocketOriginMiddleware(IWebsocketMiddleware):
    """Apply web socket origin policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.
        allowed_origins (frozenset): Allowed origins.

    Methods:
        None.

    Example:
        >>> from middlewares.websocket.origin import WebSocketOriginMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(WebSocketOriginMiddleware).parameters
        True
    """

    def __init__(
        self, app: ASGIApp, allowed_origins: Sequence[str] | None = None, *args: Any, **kwargs: Any
    ) -> None:
        """Initialize WebSocketOriginMiddleware.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            allowed_origins (Sequence[str] | None): Allowed origins.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app
        if allowed_origins is None:
            allowed_origins = first_env("WEBSOCKET_ALLOWED_ORIGINS", default="").split(",")
        self.allowed_origins = frozenset(origin.strip() for origin in allowed_origins if origin.strip())

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply web socket origin to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "websocket" or self._allowed(HTTPConnection(scope)):
            await self.app(scope, receive, send)
            return
        response = error_response(
            HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, "This website may not connect"
        )
        await refuse_websocket(response, scope, receive, send)

    def _allowed(self, connection: HTTPConnection) -> bool:
        # CORS does not cover WebSockets. Only a browser sends an origin.
        """Return allowed for WebSocketOriginMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            bool: Whether the allowed check succeeds.

        Raises:
            None.
        """
        origin = connection.headers.get("origin")
        if not origin:
            # A browser always sends one. Without it, a cookie is not trusted.
            return "cookie" not in connection.headers
        return origin in self.allowed_origins or urlsplit(origin).netloc == connection.headers.get("host")
