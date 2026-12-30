"""Apply blacklist policy to the request lifecycle.

Import BlacklistMiddleware from middlewares.access.blacklist. Install the middleware through the application middleware factory.

Class:
    BlacklistMiddleware: Apply blacklist policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.access.blacklist import BlacklistMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(BlacklistMiddleware.dispatch).parameters
    True
"""

from collections.abc import Sequence
from typing import Any

from starlette.requests import HTTPConnection
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.context import Context
from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPStatus
from constants.middleware.blacklist import BlacklistType
from middlewares.access.abstraction import IAccessMiddleware
from utilities.request.client import client_ip, device_id, route_path
from utilities.request.response import error_response
from utilities.security.blacklist import BlacklistUtility
from utilities.websocket import refuse_websocket


class BlacklistMiddleware(IAccessMiddleware):
    """Apply blacklist policy to the request lifecycle.

    Attributes:
        blacklist (BlacklistUtility): Injected blacklist utility.
        types (tuple): Types available for lookup by this component.

    Methods:
        dispatch(request, call_next) (Any): Dispatch blacklist middleware.

    Example:
        >>> from middlewares.access.blacklist import BlacklistMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(BlacklistMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self, app: Any, blacklist: BlacklistUtility, types: Sequence[str], *args: Any, **kwargs: Any
    ) -> None:
        """Initialize BlacklistMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            blacklist (BlacklistUtility): Injected blacklist utility.
            types (Sequence[str]): Types available for lookup by this component.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.blacklist = blacklist
        self.types = tuple(types)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply blacklist to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "websocket":
            await super().__call__(scope, receive, send)
            return
        refusal = self._refusal(HTTPConnection(scope))
        if refusal is not None:
            await refuse_websocket(refusal, scope, receive, send)
            return
        await self.app(scope, receive, send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch blacklist middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for BlacklistMiddleware.

        Raises:
            None.
        """
        refusal = self._refusal(request)
        return refusal if refusal is not None else await call_next(request)

    def _refusal(self, connection: HTTPConnection) -> Response | None:
        """Return refusal for BlacklistMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            Response | None: Refusal result for BlacklistMiddleware.

        Raises:
            None.
        """
        if connection.scope["type"] == "http" and route_path(connection.scope) in {"/health", "/ready"}:
            return None
        if not self.blacklist.ready:
            return error_response(503, ExceptionKey.SERVICE_UNAVAILABLE, ExceptionMessage.SERVICE_UNAVAILABLE)
        caller = self._caller(connection)
        if not any(self.blacklist.is_blocked(name, caller[name]) for name in self.types):
            return None
        return error_response(HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, ExceptionMessage.FORBIDDEN)

    @staticmethod
    def _caller(connection: HTTPConnection) -> dict[str, Any]:
        """Return caller for BlacklistMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            dict[str, Any]: Caller result for BlacklistMiddleware.

        Raises:
            None.
        """
        return {
            BlacklistType.IP: client_ip(connection),
            BlacklistType.DEVICE: device_id(connection),
            BlacklistType.USER: getattr(connection.state, Context.USER_URN, None),
            BlacklistType.TENANT: getattr(connection.state, Context.TENANT_URN, None),
        }
