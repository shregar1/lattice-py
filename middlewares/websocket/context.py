"""Apply web socket context policy to the request lifecycle.

Import WebSocketContextMiddleware from middlewares.websocket.context. Install the middleware through the application middleware factory.

Class:
    WebSocketContextMiddleware: Apply web socket context policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.websocket.context import WebSocketContextMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(WebSocketContextMiddleware).parameters
    True
"""

import re
from typing import Any
from uuid import uuid4

from starlette.requests import HTTPConnection
from starlette.types import ASGIApp, Receive, Scope, Send

from constants.middleware import MiddlewareHeader
from constants.middleware.websocket import WebSocketLimit
from middlewares.websocket.abstraction import IWebsocketMiddleware
from utilities.request.client import client_ip, route_path
from utilities.request.context import clear_request_context, set_request_context


class WebSocketContextMiddleware(IWebsocketMiddleware):
    """Apply web socket context policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.

    Methods:
        None.

    Example:
        >>> from middlewares.websocket.context import WebSocketContextMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(WebSocketContextMiddleware).parameters
        True
    """

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        """Initialize WebSocketContextMiddleware with app, args, kwargs.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply web socket context to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return
        connection = HTTPConnection(scope)
        urn = str(uuid4())
        reference = (
            connection.headers.get(MiddlewareHeader.REFERENCE_URN)
            or connection.query_params.get(WebSocketLimit.REFERENCE_PARAM)
            or ""
        )
        values = {
            "urn": urn,
            "reference_urn": reference if re.fullmatch(r"[A-Za-z0-9:._-]{1,128}", reference) else urn,
            "ip_address": client_ip(connection),
            "user_agent": connection.headers.get("user-agent"),
            "api_name": route_path(scope),
        }
        # Start empty so one connection can never inherit another's identity.
        clear_request_context()
        set_request_context(**values)
        for key, value in values.items():
            setattr(connection.state, key, value)
        try:
            await self.app(scope, receive, send)
        finally:
            clear_request_context()
