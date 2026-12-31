"""Apply JWT authentication policy to the request lifecycle.

Import JWTAuthenticationMiddleware from middlewares.auth.jwt. Install the middleware through the application middleware factory.

Class:
    JWTAuthenticationMiddleware: Apply JWT authentication policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.auth.jwt import JWTAuthenticationMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(JWTAuthenticationMiddleware.dispatch).parameters
    True
"""

import fnmatch
import jwt
from collections.abc import Sequence
from typing import Any

from pydantic import ValidationError
from starlette.requests import HTTPConnection
from starlette.types import Message, Receive, Scope, Send

from constants.api.agent_action import AgentAction
from constants.exception import ExceptionKey
from constants.http import HTTPMethod, HTTPStatus
from constants.layer.utility import Utility
from constants.middleware.websocket import WebSocketLimit
from dependencies.dto import dto_type
from dependencies.utility import UtilityDependency
from dtos.middleware.api import APIDTO
from dtos.middleware.request_context import PostRequestContext
from middlewares.auth.abstraction import IAuthMiddleware
from startup import logger
from utilities.request.client import route_path
from utilities.request.context import set_request_context
from utilities.request.response import error_response
from utilities.security.jwt import JWTUtility
from utilities.websocket import refuse_websocket


class JWTAuthenticationMiddleware(IAuthMiddleware):
    """Apply JWT authentication policy to the request lifecycle.

    Attributes:
        jwt_utility (bool): Jwt utility.
        public_paths (tuple): Public paths.

    Methods:
        dispatch(request, call_next) (Any): Dispatch JWT authentication middleware.

    Example:
        >>> from middlewares.auth.jwt import JWTAuthenticationMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(JWTAuthenticationMiddleware.dispatch).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        jwt_utility: JWTUtility | None = None,
        public_paths: Sequence[str] = (),
        *args: Any,
        apis: Sequence[APIDTO] = (),
        **kwargs: Any,
    ) -> None:
        """Initialize JWTAuthenticationMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            jwt_utility (JWTUtility | None): Jwt utility.
            public_paths (Sequence[str]): Public paths.
            args (Any): Additional positional arguments.
            apis (Sequence[APIDTO]): Apis.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.jwt_utility = jwt_utility or UtilityDependency(Utility.JWT).resolve()
        self.public_paths = tuple(public_paths)
        self._login_apis = tuple(api for api in apis if api.agent_access.action == AgentAction.LOGIN)
        self._protected_apis = tuple(api for api in apis if api.agent_access.action != AgentAction.LOGIN)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply JWT authentication to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] == "http" and (
            scope["method"] == HTTPMethod.OPTIONS or self._is_public(HTTPConnection(scope))
        ):
            await self.app(scope, receive, send)
            return
        if scope["type"] != "websocket":
            await super().__call__(scope, receive, send)
            return
        connection = HTTPConnection(scope)
        token = self._protocol_token(connection)
        if not self._is_public(connection):
            refusal = self._authenticate(connection, token)
            if refusal is not None:
                await refuse_websocket(refusal, scope, receive, send)
                return

        async def accepting_send(message: Message) -> None:
            # A browser drops the connection unless one of its subprotocols is accepted.
            """Process accepting send.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            if token and message["type"] == "websocket.accept" and not message.get("subprotocol"):
                message = {**message, "subprotocol": WebSocketLimit.TOKEN_PROTOCOL}
            await send(message)

        await self.app(scope, receive, accepting_send)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch JWT authentication middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for JWTAuthenticationMiddleware.

        Raises:
            None.
        """
        refusal = self._authenticate(request)
        if refusal is not None:
            return refusal
        post = getattr(request.state, "post_context", None)
        if post is None:
            return await call_next(request)
        with logger.contextualize(
            user_urn=post.user_urn, user_type_code=post.user_type_code, tenant_urn=post.tenant_urn
        ):
            return await call_next(request)

    def _is_public(self, connection: HTTPConnection) -> bool:
        """Return is public for JWTAuthenticationMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            bool: Whether the is public check succeeds.

        Raises:
            None.
        """
        path = route_path(connection.scope)
        if any(fnmatch.fnmatchcase(path, pattern) for pattern in self.public_paths):
            return True
        method = connection.scope.get("method", HTTPMethod.WEBSOCKET)
        # A broad login pattern must not make an overlapping protected route public.
        return any(api.matches(method, path) for api in self._login_apis) and not any(
            api.matches(method, path) for api in self._protected_apis
        )

    @staticmethod
    def _protocol_token(connection: HTTPConnection) -> str:
        """Return protocol token for JWTAuthenticationMiddleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.

        Returns:
            str: Protocol token result for JWTAuthenticationMiddleware.

        Raises:
            None.
        """
        protocols = connection.headers.get("sec-websocket-protocol", "").split(",")
        names = [name.strip() for name in protocols]
        return names[1] if len(names) == 2 and names[0] == WebSocketLimit.TOKEN_PROTOCOL else ""

    def _authenticate(self, connection: HTTPConnection, protocol_token: str = "") -> Any:
        """Authenticate JWT authentication middleware.

        Args:
            connection (HTTPConnection): Open database connection for this unit of work.
            protocol_token (str): Protocol token.

        Returns:
            Any: Authenticate result for JWTAuthenticationMiddleware.

        Raises:
            None.
        """
        scheme, _, token = connection.headers.get("authorization", "").partition(" ")
        if not scheme and protocol_token:
            scheme, token = "bearer", protocol_token
        if scheme.lower() != "bearer" or not token:
            return self._reject("Sign in to continue")
        try:
            claims = self.jwt_utility.decode_access_token(token.strip())
        except jwt.InvalidTokenError:
            return self._reject("The access token is invalid or has expired")
        pre = getattr(connection.state, "pre_context", None)
        if pre is not None:
            try:
                post = dto_type(PostRequestContext).authenticated(
                    pre,
                    user_id=claims.get("user_id"),
                    user_urn=claims["sub"],
                    user_type_id=claims.get("user_type_id"),
                    user_type_code=claims.get("user_type_code") or None,
                    tenant_urn=claims.get("tenant_urn"),
                )
            except ValidationError:
                return self._reject("Invalid user context")
            connection.state.post_context = connection.state.request_context = post
            connection.state.user_id = post.user_id
            connection.state.user_type_id = post.user_type_id
            set_request_context(
                post_context=post,
                request_context=post,
                user_id=post.user_id,
                user_type_id=post.user_type_id,
                user_type_code=post.user_type_code,
            )
        connection.state.claims = claims
        connection.state.user_urn = claims["sub"]
        connection.state.tenant_urn = claims.get("tenant_urn")
        set_request_context(user_urn=claims["sub"], tenant_urn=claims.get("tenant_urn"), claims=claims)
        return None

    @staticmethod
    def _reject(message: str) -> Any:
        """Reject JWT authentication middleware.

        Args:
            message (str): Message associated with the operation.

        Returns:
            Any: Reject result for JWTAuthenticationMiddleware.

        Raises:
            None.
        """
        return error_response(
            HTTPStatus.UNAUTHORIZED,
            ExceptionKey.UNAUTHORIZED,
            message,
            headers={"www-authenticate": "Bearer"},
        )
