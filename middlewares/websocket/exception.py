from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send
from starlette.websockets import WebSocketDisconnect

from constants.middleware.websocket import WebSocketClose
from middlewares.websocket.abstraction import IWebsocketMiddleware
from startup import logger


class WebSocketExceptionMiddleware(IWebsocketMiddleware):
    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return
        closed = False

        async def tracked_receive() -> Message:
            nonlocal closed
            message = await receive()
            closed = closed or message["type"] == "websocket.disconnect"
            return message

        async def tracked_send(message: Message) -> None:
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
