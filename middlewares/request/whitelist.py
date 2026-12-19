from collections.abc import Sequence
from typing import Any

from starlette.requests import HTTPConnection
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.context import Context
from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPHeader, HTTPMethod, HTTPStatus
from constants.middleware import MiddlewareHeader
from constants.middleware.websocket import WebSocketLimit
from constants.middleware.whitelist import Whitelist
from dtos.middleware.api import APIDTO
from dtos.middleware.whitelist import WhitelistConditionDTO, WhitelistRuleDTO
from middlewares.abstraction import IMiddleware
from utilities.request.client import client_ip
from utilities.response import error_response
from utilities.websocket import refuse_websocket


# Add it so that it runs after JWTAuthenticationMiddleware, which finds the user and tenant.
class WhitelistMiddleware(IMiddleware):
    def __init__(
        self,
        app: Any,
        rules: Sequence[WhitelistRuleDTO] | None = None,
        apis: Sequence[APIDTO] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.rules = tuple(Whitelist.RULES if rules is None else rules)
        self.apis = tuple(Whitelist.APIS if apis is None else apis)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket":
            await super().__call__(scope, receive, send)
            return
        refusal = self._refusal(HTTPConnection(scope), HTTPMethod.WEBSOCKET)
        if refusal is not None:
            await refuse_websocket(refusal, scope, receive, send)
            return
        await self.app(scope, receive, send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        refusal = self._refusal(request, request.method)
        return refusal if refusal is not None else await call_next(request)

    def _refusal(self, connection: HTTPConnection, method: str) -> Response | None:
        path = connection.url.path
        rules: list[WhitelistConditionDTO] = [rule for rule in self.rules if rule.matches(method, path)]
        rules += [api.whitelist for api in self.apis if api.whitelist and api.matches(method, path)]
        if not rules:
            return None
        caller = self._caller(connection, method)
        if all(rule.allows(caller) for rule in rules):
            return None
        return error_response(HTTPStatus.FORBIDDEN, ExceptionKey.FORBIDDEN, ExceptionMessage.FORBIDDEN)

    @staticmethod
    def _caller(connection: HTTPConnection, method: str) -> dict[str, Any]:
        state = connection.state
        claims = getattr(state, Context.CLAIMS, None) or {}
        device = connection.headers.get(MiddlewareHeader.DEVICE_ID)
        if method == HTTPMethod.WEBSOCKET:
            device = device or connection.query_params.get(WebSocketLimit.DEVICE_PARAM)
        return {
            "user_ids": getattr(state, Context.USER_URN, None),
            "tenant_ids": getattr(state, Context.TENANT_URN, None),
            "user_types": claims.get(Context.USER_TYPE_CODE),
            "device_ids": device,
            "ips": client_ip(connection),
            "origins": connection.headers.get(HTTPHeader.ORIGIN),
        }

    @property
    def entity(self) -> str:
        return type(self).__name__
