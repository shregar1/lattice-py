"""Bound concurrent HTTP handlers before reading request bodies.

Install this middleware inside correlation, transaction logging and monitoring.

Class:
    HTTPConcurrencyMiddleware: Reject excess requests without queuing work.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.request.concurrency import HTTPConcurrencyMiddleware
    >>> callable(HTTPConcurrencyMiddleware)
    True
"""

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from constants.middleware import MiddlewareHeader
from middlewares.request.abstraction import IRequestMiddleware
from utilities.metrics import increment
from utilities.performance import RequestBudget
from utilities.request.response import error_response


class HTTPConcurrencyMiddleware(IRequestMiddleware):
    """Reject excess requests without queuing work.

    Attributes:
        app (ASGIApp): Next middleware in the chain.

    Methods:
        None.

    Example:
        >>> from middlewares.request.concurrency import HTTPConcurrencyMiddleware
        >>> callable(HTTPConcurrencyMiddleware)
        True
    """

    def __init__(self, app: ASGIApp, max_in_flight: int, budget: RequestBudget | None = None) -> None:
        """Allocate a separate admission budget for this application.

        Args:
            app (ASGIApp): Downstream handler.
            max_in_flight (int): Maximum number of active HTTP requests.
            budget (RequestBudget | None): Application admission and deadline policy.

        Returns:
            None.

        Raises:
            ValueError: The budget must be positive.
        """
        if type(max_in_flight) is not int or max_in_flight < 1:
            raise ValueError("max_in_flight must be a positive integer")
        self.app = app
        self._slots = budget or RequestBudget(max_in_flight)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Reserve a slot until the ASGI operation returns, fails or is cancelled.

        Args:
            scope (Scope): Connection and request metadata.
            receive (Receive): Read an ASGI event.
            send (Send): Forward an ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def respond(message: Message) -> None:
            """Pace retries on safe connections and close HTTP/1 with unread bodies.

            Args:
                message (Message): Outgoing ASGI event.

            Returns:
                None.

            Raises:
                None.
            """
            if (
                message["type"] == "http.response.start"
                and message["status"] in (429, 503)
                and scope.get("http_version", "1.1").startswith("1.")
            ):
                headers = MutableHeaders(scope=message)
                if MiddlewareHeader.RETRY_AFTER in headers:
                    request = Headers(scope=scope)
                    reusable = (
                        scope.get("http_version", "1.1") == "1.1"
                        and scope["method"] in {"GET", "HEAD"}
                        and request.getlist("content-length") in ([], ["0"])
                        and not any(name in request for name in ("transfer-encoding", "expect", "upgrade"))
                    )
                    if reusable:
                        scope.setdefault("state", {})["pause_retries"] = True
                    else:
                        headers["connection"] = "close"
            await send(message)

        async def timeout() -> None:
            """Send a single correlated timeout before response headers.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            response = error_response(
                HTTPStatus.GATEWAY_TIMEOUT,
                "READ_TIMEOUT",
                "Read deadline exceeded.",
                headers={
                    "cache-control": "no-store",
                    **({"connection": "close"} if scope.get("http_version", "1.1").startswith("1.") else {}),
                },
            )
            await response(scope, receive, respond)

        if self._slots.acquire():
            try:
                await self._slots.dispatch(self.app, scope, receive, respond, timeout)
            finally:
                self._slots.release()
            return

        increment("http_concurrency_rejections")
        headers = {MiddlewareHeader.RETRY_AFTER: "1", "cache-control": "no-store"}
        response = error_response(
            HTTPStatus.SERVICE_UNAVAILABLE,
            ExceptionKey.SERVICE_UNAVAILABLE,
            "All request slots are busy. Try again shortly.",
            headers=headers,
        )
        await response(scope, receive, respond)
