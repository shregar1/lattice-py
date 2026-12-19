from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.middleware.websocket import WebSocketClose


async def refuse_websocket(response: Response, scope: Scope, receive: Receive, send: Send) -> None:
    if "websocket.http.response" in (scope.get("extensions") or {}):
        await response(scope, receive, send)
    else:
        await send({"type": "websocket.close", "code": WebSocketClose.POLICY_VIOLATION})
