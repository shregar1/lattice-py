"""Reserve a worker slot before FastAPI reads or spools a multipart file.

Import UploadConcurrencyMiddleware from middlewares.request.upload_concurrency. Install the middleware through the application middleware factory.

Class:
    UploadConcurrencyMiddleware: Reserve a worker slot before FastAPI reads or spools a multipart file.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.request.upload_concurrency import UploadConcurrencyMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(UploadConcurrencyMiddleware).parameters
    True
"""

from asyncio import BoundedSemaphore

from starlette.types import ASGIApp, Receive, Scope, Send

from constants.api.definition import APIDefinition
from constants.context import Context
from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from constants.middleware import MiddlewareHeader
from middlewares.request.abstraction import IRequestMiddleware
from utilities.metrics import increment
from utilities.request.client import route_path
from utilities.request.response import error_response


class UploadConcurrencyMiddleware(IRequestMiddleware):
    """Reserve a worker slot before FastAPI reads or spools a multipart file.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.

    Methods:
        None.

    Example:
        >>> from middlewares.request.upload_concurrency import UploadConcurrencyMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(UploadConcurrencyMiddleware).parameters
        True
    """

    def __init__(self, app: ASGIApp, max_concurrent: int) -> None:
        """Initialize UploadConcurrencyMiddleware with app, max_concurrent.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            max_concurrent (int): Max concurrent.

        Returns:
            None.

        Raises:
            ValueError: Max_concurrent must be positive.
        """
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be positive")
        self.app = app
        self._slots = BoundedSemaphore(max_concurrent)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply upload concurrency to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http" or not APIDefinition.DOCUMENT_UPLOAD.matches(
            scope["method"], route_path(scope)
        ):
            await self.app(scope, receive, send)
            return

        # FastAPI runs route dependencies after parsing multipart data. Check
        # the same role list here before reserving a slot or reading a byte.
        claims = scope.get("state", {}).get(Context.CLAIMS) or {}
        if claims.get(Context.USER_TYPE_CODE) not in APIDefinition.DOCUMENT_UPLOAD.user_types:
            response = error_response(HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, "Access forbidden")
            await response(scope, receive, send)
            return

        # Never queue another request body. Acquiring an available slot does
        # not suspend, and the context releases it even on cancellation.
        if self._slots.locked():
            increment("upload_concurrency_rejections")
            response = error_response(
                HTTPStatus.SERVICE_UNAVAILABLE,
                ExceptionKey.SERVICE_UNAVAILABLE,
                "All upload slots are busy. Try again shortly.",
                headers={MiddlewareHeader.RETRY_AFTER: "1"},
            )
            await response(scope, receive, send)
            return
        async with self._slots:
            await self.app(scope, receive, send)
