import fnmatch
from collections.abc import Sequence
from typing import Any

import jwt

from middlewares.abstraction import IMiddleware
from utilities.jwt import JWTUtility
from utilities.request.context import set_request_context
from utilities.response import error_response


class JWTAuthenticationMiddleware(IMiddleware):
    def __init__(
        self,
        app: Any,
        jwt_utility: JWTUtility | None = None,
        public_paths: Sequence[str] = (),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.jwt_utility = jwt_utility or JWTUtility()
        self.public_paths = tuple(public_paths)

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        if request.method == "OPTIONS" or any(
            fnmatch.fnmatch(request.url.path, pattern) for pattern in self.public_paths
        ):
            return await call_next(request)
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        if scheme.lower() != "bearer" or not token:
            return self._reject("Sign in to continue")
        try:
            claims = self.jwt_utility.decode_access_token(token.strip())
        except jwt.InvalidTokenError:
            return self._reject("The access token is invalid or has expired")
        request.state.claims = claims
        request.state.user_urn = claims["sub"]
        request.state.tenant_urn = claims.get("tenant_urn")
        set_request_context(user_urn=claims["sub"], tenant_urn=claims.get("tenant_urn"), claims=claims)
        return await call_next(request)

    @staticmethod
    def _reject(message: str) -> Any:
        return error_response(401, "UNAUTHORIZED", message, headers={"www-authenticate": "Bearer"})

    @property
    def entity(self) -> str:
        return type(self).__name__
