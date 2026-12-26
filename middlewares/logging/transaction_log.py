import json
import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from startup import logger


class TransactionLogMiddleware:
    """Record one HTTP transaction, including rejections before routing."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()
        status = 500

        async def track_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, track_status)
        finally:
            state = scope.get("state", {})
            # Literal paths and query strings can contain credentials or document identifiers.
            route = getattr(scope.get("route"), "path", "unmatched")
            logger.info(
                "transaction {} {} status={} elapsed_ms={:.2f} urn={} user_urn={}",
                scope["method"],
                route,
                status,
                (time.perf_counter() - started) * 1000,
                state.get("urn"),
                json.dumps(state.get("user_urn")),
            )
