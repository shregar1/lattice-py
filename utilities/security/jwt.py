import jwt
import time
from typing import Any
from uuid import uuid4

from constants.context import Context
from utilities.env import first_env
from utilities.request.context import get_request_context
from utilities.security.abstraction import ISecurityUtility


class JWTUtility(ISecurityUtility):
    ACCESS: str = "access"
    REFRESH: str = "refresh"
    # Tokens are signed with a shared secret, so only these fit.
    ALGORITHMS: tuple[str, ...] = ("HS256", "HS384", "HS512")

    def __init__(
        self,
        secret: str | None = None,
        refresh_secret: str | None = None,
        issuer: str | None = None,
        audience: str | None = None,
        algorithm: str = "HS256",
        access_ttl_seconds: int = 3600,
        refresh_ttl_seconds: int = 7 * 24 * 3600,
        *args: Any,
        previous_secret: str = "",
        previous_refresh_secret: str = "",
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.secret = secret or first_env("JWT_SECRET")
        self.refresh_secret = refresh_secret or first_env("JWT_REFRESH_SECRET")
        if not self.secret or not self.refresh_secret:
            raise RuntimeError("Set JWT_SECRET and JWT_REFRESH_SECRET")
        self.previous_secret = previous_secret
        self.previous_refresh_secret = previous_refresh_secret
        self.issuer = issuer or first_env("JWT_ISSUER", default="lattice")
        self.audience = audience or first_env("JWT_AUDIENCE", default="lattice-api")
        if algorithm not in self.ALGORITHMS:
            raise RuntimeError(f"The JWT algorithm must be one of {', '.join(self.ALGORITHMS)}")
        self.algorithm = algorithm
        self.access_ttl_seconds = access_ttl_seconds
        self.refresh_ttl_seconds = refresh_ttl_seconds

    def create_access_token(self, subject: str, **claims: Any) -> str:
        return self._encode(subject, self.ACCESS, self.secret, self.access_ttl_seconds, claims)

    def create_refresh_token(self, subject: str, **claims: Any) -> str:
        return self._encode(subject, self.REFRESH, self.refresh_secret, self.refresh_ttl_seconds, claims)

    def decode_access_token(self, token: str) -> dict[str, Any]:
        return self._verify(token, self.ACCESS, self.secret, self.previous_secret)

    def decode_refresh_token(self, token: str) -> dict[str, Any]:
        return self._verify(token, self.REFRESH, self.refresh_secret, self.previous_refresh_secret)

    def _verify(self, token: str, purpose: str, secret: str, previous: str) -> dict[str, Any]:
        try:
            return self._decode(token, purpose, secret)
        except jwt.InvalidSignatureError:
            if not previous:
                raise
            return self._decode(token, purpose, previous)

    def _encode(self, subject: str, purpose: str, secret: str, ttl: int, claims: dict[str, Any]) -> str:
        now = int(time.time())
        # A token issued to an agent works only with that agent's keys.
        agent = get_request_context(Context.AGENT)
        if agent:
            claims = {**claims, Context.AGENT: agent}
        payload = {
            **claims,
            "sub": subject,
            "type": purpose,
            "iat": now,
            "exp": now + ttl,
            "iss": self.issuer,
            "aud": self.audience,
            "jti": str(uuid4()),
        }
        return jwt.encode(payload, secret, algorithm=self.algorithm)

    def _decode(self, token: str, purpose: str, secret: str) -> dict[str, Any]:
        claims = jwt.decode(
            token,
            secret,
            algorithms=[self.algorithm],
            audience=self.audience,
            issuer=self.issuer,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "jti", "type"]},
        )
        tenant = claims.get("tenant_urn")
        if tenant is not None and (
            not isinstance(tenant, str) or not tenant.strip() or len(tenant) > 255 or "\x00" in tenant
        ):
            raise jwt.InvalidTokenError("Invalid tenant")
        if (
            not isinstance(claims["sub"], str)
            or not claims["sub"].strip()
            or len(claims["sub"]) > 255
            or "\x00" in claims["sub"]
        ):
            raise jwt.InvalidTokenError("Invalid subject")
        if claims["type"] != purpose:
            raise jwt.InvalidTokenError("Invalid token purpose")
        return claims

    @property
    def entity(self) -> str:
        return type(self).__name__
