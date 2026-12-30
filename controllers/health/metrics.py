import secrets
import time

from starlette.datastructures import Headers
from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from middlewares.abstraction import IMiddleware
from utilities.metrics import exposition, observe
from utilities.request.client import route_path


class MonitoringMiddleware(IMiddleware):
    """One process per scrape target. No URL, identity or user-provided labels."""

    def __init__(self, app: ASGIApp, token: str):
        self.app = app
        self.authorization = f"Bearer {token}".encode() if token else None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        if self.authorization and scope["method"] == "GET" and route_path(scope) == "/metrics":
            auth = Headers(scope=scope).get("authorization", "").encode("latin1")
            if secrets.compare_digest(auth, self.authorization):
                response = PlainTextResponse(
                    exposition(scope["app"].state),
                    media_type="text/plain; version=0.0.4",
                    headers={"cache-control": "no-store"},
                )
            else:
                response = PlainTextResponse(
                    "Unauthorized", status_code=401, headers={"www-authenticate": "Bearer"}
                )
            await response(scope, receive, send)
            return
        start = time.monotonic()
        status = 500

        async def record(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, record)
        finally:
            observe(status, time.monotonic() - start)
