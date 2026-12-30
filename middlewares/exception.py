from typing import Any

from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.middleware import MiddlewareHeader, UnhandledException
from middlewares.abstraction import IMiddleware
from startup import logger
from utilities.request.response import error_response


class ExceptionMiddleware(IMiddleware):
    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False

        async def tracked(message: Message) -> None:
            nonlocal started
            started = started or message["type"] == "http.response.start"
            await send(message)

        try:
            await self.app(scope, receive, tracked)
        except Exception as exc:
            state = Request(scope).state
            urn = getattr(state, "urn", "")
            # Exception messages and literal URLs may include provider data or caller credentials.
            route = getattr(scope.get("route"), "path", "unmatched")
            logger.error("Unhandled {} on {}, transaction {}", type(exc).__name__, route, urn)
            if started:
                # Part of the response is already sent, so it can only be cut short.
                raise
            response = error_response(
                500,
                UnhandledException.KEY,
                UnhandledException.MESSAGE,
                headers={MiddlewareHeader.TRANSACTION_URN: urn} if urn else None,
                urn=urn,
                reference_urn=getattr(state, "reference_urn", None),
            )
            await response(scope, receive, send)
