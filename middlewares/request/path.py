from typing import ClassVar

from starlette.types import ASGIApp, Receive, Scope, Send

from middlewares.request.abstraction import IRequestMiddleware
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket


# The router ignores a line break at the end of a path, but the checks that compare paths do not.
# "/item%0A" would reach the API of "/item" without them, so no path may hold a control character.
class PathMiddleware(IRequestMiddleware):
    CONTROL_CHARACTERS: ClassVar[frozenset[str]] = frozenset(map(chr, (*range(0x20), 0x7F)))

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket") or self.CONTROL_CHARACTERS.isdisjoint(scope["path"]):
            await self.app(scope, receive, send)
            return
        response = error_response(400, "INVALID_PATH", "The URL contains a character that is not allowed")
        if scope["type"] == "websocket":
            await refuse_websocket(response, scope, receive, send)
        else:
            await response(scope, receive, send)
