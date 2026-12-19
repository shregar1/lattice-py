from typing import Any

from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from startup import logger
from utilities.response import error_response


class ExceptionMiddleware:
    MESSAGE: str = "Something went wrong on our side. Please try again later."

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
            # The full error stays in the server log; the URN links it to the response.
            logger.opt(exception=exc).error("Unhandled error on {}, transaction {}", scope["path"], urn)
            if started:
                # Part of the response is already sent, so it can only be cut short.
                raise
            response = error_response(
                500,
                "INTERNAL_SERVER_ERROR",
                self.MESSAGE,
                headers={"x-transaction-urn": urn} if urn else None,
                urn=urn,
                reference_urn=getattr(state, "reference_urn", None),
            )
            await response(scope, receive, send)
