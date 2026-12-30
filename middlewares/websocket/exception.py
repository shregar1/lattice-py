"""Apply web socket exception policy to the request lifecycle.

Import WebSocketExceptionMiddleware from middlewares.websocket.exception. Install the middleware through the application middleware factory.

Class:
    WebSocketExceptionMiddleware: Apply web socket exception policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.websocket.exception import WebSocketExceptionMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(WebSocketExceptionMiddleware).parameters
    True
"""

from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send
from starlette.websockets import WebSocketDisconnect

from constants.middleware.websocket import WebSocketClose
from middlewares.websocket.abstraction import IWebsocketMiddleware
from startup import logger


class WebSocketExceptionMiddleware(IWebsocketMiddleware):
    """Apply web socket exception policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.

    Methods:
        None.

    Example:
        >>> from middlewares.websocket.exception import WebSocketExceptionMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(WebSocketExceptionMiddleware).parameters
        True
    """

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        """Initialize WebSocketExceptionMiddleware with app, args, kwargs.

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
        """Apply web socket exception to the ASGI exchange.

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
        closed = False

        async def tracked_receive() -> Message:
            """Return tracked receive.

            Args:
                None.

            Returns:
                Message: Message returned to the caller.

            Raises:
                None.
            """
            nonlocal closed
            message = await receive()
            closed = closed or message["type"] == "websocket.disconnect"
            return message

        async def tracked_send(message: Message) -> None:
            """Process tracked send.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            nonlocal closed
            closed = closed or message["type"] in (
                "websocket.close",
                "websocket.http.response.start",
            )
            await send(message)

        try:
            await self.app(scope, tracked_receive, tracked_send)
        except WebSocketDisconnect:
            # The client left while the handler was waiting for it.
            return
        except Exception as exc:  # noqa: BLE001 - final exception boundary for open sockets
            route = getattr(scope.get("route"), "path", "unmatched")
            logger.error("WebSocket failed on {} ({})", route, type(exc).__name__)
            if not closed:
                await send(
                    {
                        "type": "websocket.close",
                        "code": WebSocketClose.INTERNAL_ERROR,
                        "reason": "Internal server error",
                    }
                )
