"""Apply exception policy to the request lifecycle.

Import ExceptionMiddleware from middlewares.exception. Install the middleware through the application middleware factory.

Class:
    ExceptionMiddleware: Apply exception policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.exception import ExceptionMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(ExceptionMiddleware).parameters
    True
"""

from typing import Any

from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.middleware import MiddlewareHeader, UnhandledException
from middlewares.abstraction import IMiddleware
from startup import logger
from utilities.request.response import error_response


class ExceptionMiddleware(IMiddleware):
    """Apply exception policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.

    Methods:
        None.

    Example:
        >>> from middlewares.exception import ExceptionMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(ExceptionMiddleware).parameters
        True
    """

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        """Initialize ExceptionMiddleware with app, args, kwargs.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply exception to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False

        async def tracked(message: Message) -> None:
            """Process tracked.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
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
