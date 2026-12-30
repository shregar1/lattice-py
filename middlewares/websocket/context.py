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
    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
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
