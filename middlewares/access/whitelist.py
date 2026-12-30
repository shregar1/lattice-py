"""Apply whitelist policy to the request lifecycle.

Import WhitelistMiddleware from middlewares.access.whitelist. Install the middleware through the application middleware factory.

Class:
    WhitelistMiddleware: Apply whitelist policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.access.whitelist import WhitelistMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(WhitelistMiddleware.dispatch).parameters
    True
"""

from collections.abc import Sequence
from typing import Any

from starlette.requests import HTTPConnection
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.context import Context
from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPHeader, HTTPMethod, HTTPStatus
from constants.middleware.whitelist import Whitelist
from dtos.middleware.api import APIDTO
from dtos.middleware.whitelist import WhitelistConditionDTO, WhitelistRuleDTO
from middlewares.access.abstraction import IAccessMiddleware
from utilities.request.client import client_ip, device_id, route_path
from utilities.request.response import error_response
from utilities.websocket import refuse_websocket


# Add it so that it runs after JWTAuthenticationMiddleware, which finds the user and tenant.
class WhitelistMiddleware(IAccessMiddleware):
    """Apply whitelist policy to the request lifecycle.

    Attributes:
        rules (tuple): Rules.
        apis (tuple): Apis.

    Methods:
        dispatch(request, call_next) (Any): Dispatch whitelist middleware.

    Example:
        >>> from middlewares.access.whitelist import WhitelistMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(WhitelistMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        rules: Sequence[WhitelistRuleDTO] | None = None,
        apis: Sequence[APIDTO] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize WhitelistMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            rules (Sequence[WhitelistRuleDTO] | None): Rules.
            apis (Sequence[APIDTO] | None): Apis.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.rules = tuple(Whitelist.RULES if rules is None else rules)
        self.apis = tuple(Whitelist.APIS if apis is None else apis)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply whitelist to the ASGI exchange.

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
        refusal = self._refusal(HTTPConnection(scope), HTTPMethod.WEBSOCKET)
        if refusal is not None:
            await refuse_websocket(refusal, scope, receive, send)
            return
        await self.app(scope, receive, send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch whitelist middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for WhitelistMiddleware.

        Raises:
            None.
        """
        refusal = self._refusal(request, request.method)
        return refusal if refusal is not None else await call_next(request)

    def _refusal(self, connection: HTTPConnection, method: str) -> Response | None:
        """Return refusal for WhitelistMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.
            method (str): HTTP verb for the operation.

        Returns:
            Response | None: Refusal result for WhitelistMiddleware.

        Raises:
            None.
        """
        path = route_path(connection.scope)
        rules: list[WhitelistConditionDTO] = [rule for rule in self.rules if rule.matches(method, path)]
        rules += [api.whitelist for api in self.apis if api.whitelist and api.matches(method, path)]
        if not rules:
            return None
        caller = self._caller(connection)
        if all(rule.allows(caller) for rule in rules):
            return None
        return error_response(HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, ExceptionMessage.FORBIDDEN)

    @staticmethod
    def _caller(connection: HTTPConnection) -> dict[str, Any]:
        """Return caller for WhitelistMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            dict[str, Any]: Caller result for WhitelistMiddleware.

        Raises:
            None.
        """
        state = connection.state
        claims = getattr(state, Context.CLAIMS, None) or {}
        return {
            "user_ids": getattr(state, Context.USER_URN, None),
            "tenant_ids": getattr(state, Context.TENANT_URN, None),
            "user_types": claims.get(Context.USER_TYPE_CODE),
            "device_ids": device_id(connection),
            "ips": client_ip(connection),
            "origins": connection.headers.get(HTTPHeader.ORIGIN),
        }
