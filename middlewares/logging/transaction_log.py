import time
from datetime import UTC, datetime

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from middlewares.logging.abstraction import ILoggingMiddleware
from services.transaction_log import TransactionLogWriter
from startup import logger
from utilities.request.client import route_path

# Fixed-interval infrastructure traffic. Metrics already count it, and one row per probe
# would dominate the table.
UNRECORDED = frozenset({"/health", "/ready", "/metrics"})


class TransactionLogMiddleware(ILoggingMiddleware):
    """Record one HTTP transaction, including rejections before routing."""

    def __init__(self, app: ASGIApp, writer: TransactionLogWriter) -> None:
        self.app = app
        self.writer = writer

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        created_at = datetime.now(UTC)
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
            elapsed = (time.perf_counter() - started) * 1000
            if route_path(scope) not in UNRECORDED:
                self.writer.record(
                    {
                        "transaction_urn": state["urn"],
                        "created_at": created_at,
                        "method": scope["method"],
                        "route": route,
                        "status": status,
                        "elapsed_ms": elapsed,
                        "user_urn": state.get("user_urn"),
                        "tenant_urn": state.get("tenant_urn"),
                    }
                )
            logger.bind(
                user_urn=state.get("user_urn"),
                user_type_code=getattr(state.get("post_context"), "user_type_code", None),
                tenant_urn=state.get("tenant_urn"),
            ).info(
                "transaction {} {} status={} elapsed_ms={:.2f} urn={}",
                scope["method"],
                route,
                status,
                elapsed,
                state["urn"],
            )
