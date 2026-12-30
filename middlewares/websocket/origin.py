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
    def __init__(
        self, app: ASGIApp, allowed_origins: Sequence[str] | None = None, *args: Any, **kwargs: Any
    ) -> None:
        self.app = app
        if allowed_origins is None:
            allowed_origins = first_env("WEBSOCKET_ALLOWED_ORIGINS", default="").split(",")
        self.allowed_origins = frozenset(origin.strip() for origin in allowed_origins if origin.strip())

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket" or self._allowed(HTTPConnection(scope)):
            await self.app(scope, receive, send)
            return
        response = error_response(
            HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, "This website may not connect"
        )
        await refuse_websocket(response, scope, receive, send)

    def _allowed(self, connection: HTTPConnection) -> bool:
        # CORS does not cover WebSockets. Only a browser sends an origin.
        origin = connection.headers.get("origin")
        if not origin:
            # A browser always sends one. Without it, a cookie is not trusted.
            return "cookie" not in connection.headers
        return origin in self.allowed_origins or urlsplit(origin).netloc == connection.headers.get("host")
