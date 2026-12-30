"""Provide reusable JWT operations.

Import JWTUtility from utilities.security.jwt.

Class:
    JWTUtility: Provide reusable JWT operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.jwt import JWTUtility
    >>> hasattr(JWTUtility, "ACCESS")
    True
"""

import jwt
import time
from typing import Any
from uuid import uuid4

from constants.context import Context
from utilities.env import first_env
from utilities.request.context import get_request_context
from utilities.security.abstraction import ISecurityUtility


class JWTUtility(ISecurityUtility):
    """Provide reusable JWT operations.

    Attributes:
        ACCESS (str): Named value for access.
        REFRESH (str): Named value for refresh.
        ALGORITHMS (tuple[str, ...]): Named value for algorithms.
        secret (bool): Secret.
        refresh_secret (bool): Refresh secret.
        previous_secret (str): Previous secret.
        previous_refresh_secret (str): Previous refresh secret.
        issuer (bool): Issuer.
        audience (bool): Audience.
        algorithm (str): Algorithm.
        access_ttl_seconds (int): Access ttl seconds.
        refresh_ttl_seconds (int): Refresh ttl seconds.
        entity (str): Name used to identify the component within its layer.

    Methods:
        create_access_token(subject, **claims) (str): Create access token.
        create_refresh_token(subject, **claims) (str): Create refresh token.
        decode_access_token(token) (dict[str, Any]): Decode access token.
        decode_refresh_token(token) (dict[str, Any]): Decode refresh token.

    Example:
        >>> from utilities.security.jwt import JWTUtility
        >>> hasattr(JWTUtility, "ACCESS")
        True
    """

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
        """Initialize JWTUtility.

        Args:
            secret (str | None): Secret.
            refresh_secret (str | None): Refresh secret.
            issuer (str | None): Issuer.
            audience (str | None): Audience.
            algorithm (str): Algorithm.
            access_ttl_seconds (int): Access ttl seconds.
            refresh_ttl_seconds (int): Refresh ttl seconds.
            args (Any): Additional positional arguments.
            previous_secret (str): Previous secret.
            previous_refresh_secret (str): Previous refresh secret.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            RuntimeError: Set JWT_SECRET and JWT_REFRESH_SECRET. The JWT algorithm must be one of ', '.join(self.algorithms).
        """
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
        """Create access token.

        Args:
            subject (str): Subject.
            claims (Any): Claims.

        Returns:
            str: Access token returned to the caller.

        Raises:
            None.
        """
        return self._encode(subject, self.ACCESS, self.secret, self.access_ttl_seconds, claims)

    def create_refresh_token(self, subject: str, **claims: Any) -> str:
        """Create refresh token.

        Args:
            subject (str): Subject.
            claims (Any): Claims.

        Returns:
            str: Refresh token returned to the caller.

        Raises:
            None.
        """
        return self._encode(subject, self.REFRESH, self.refresh_secret, self.refresh_ttl_seconds, claims)

    def decode_access_token(self, token: str) -> dict[str, Any]:
        """Decode access token.

        Args:
            token (str): Token associated with the operation.

        Returns:
            dict[str, Any]: Decode access token result for JWTUtility.

        Raises:
            None.
        """
        return self._verify(token, self.ACCESS, self.secret, self.previous_secret)

    def decode_refresh_token(self, token: str) -> dict[str, Any]:
        """Decode refresh token.

        Args:
            token (str): Token associated with the operation.

        Returns:
            dict[str, Any]: Decode refresh token result for JWTUtility.

        Raises:
            None.
        """
        return self._verify(token, self.REFRESH, self.refresh_secret, self.previous_refresh_secret)

    def _verify(self, token: str, purpose: str, secret: str, previous: str) -> dict[str, Any]:
        """Verify JWT utility.

        Args:
            token (str): Token associated with the operation.
            purpose (str): Purpose.
            secret (str): Secret.
            previous (str): Previous.

        Returns:
            dict[str, Any]: Verify result for JWTUtility.

        Raises:
            None.
        """
        try:
            return self._decode(token, purpose, secret)
        except jwt.InvalidSignatureError:
            if not previous:
                raise
            return self._decode(token, purpose, previous)

    def _encode(self, subject: str, purpose: str, secret: str, ttl: int, claims: dict[str, Any]) -> str:
        """Encode JWT utility.

        Args:
            subject (str): Subject.
            purpose (str): Purpose.
            secret (str): Secret.
            ttl (int): Ttl.
            claims (dict[str, Any]): Claims.

        Returns:
            str: Encode result for JWTUtility.

        Raises:
            None.
        """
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
        """Decode JWT utility.

        Args:
            token (str): Token associated with the operation.
            purpose (str): Purpose.
            secret (str): Secret.

        Returns:
            dict[str, Any]: Claims returned to the caller.

        Raises:
            jwt.InvalidTokenError: Invalid tenant. Invalid subject. Invalid token purpose.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
