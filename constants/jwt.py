"""Define the supported values for JWT.

Import JWT from constants.jwt.

Class:
    JWT: Define the supported values for JWT.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.jwt import JWT
    >>> hasattr(JWT, "ACCESS")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class JWT(IConstant):
    """Define the supported values for JWT.

    Attributes:
        ACCESS (Final[str]): Named value for access.
        REFRESH (Final[str]): Named value for refresh.
        HS256 (Final[str]): Named value for hs256.
        HS384 (Final[str]): Named value for hs384.
        HS512 (Final[str]): Named value for hs512.
        RS256 (Final[str]): Named value for rs256.
        SUBJECT_CLAIM (Final[str]): Named value for subject claim.
        TYPE_CLAIM (Final[str]): Named value for type claim.
        TENANT_CLAIM (Final[str]): Named value for tenant claim.
        SESSION_CLAIM (Final[str]): Named value for session claim.
        SCOPES_CLAIM (Final[str]): Named value for scopes claim.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.jwt import JWT
        >>> hasattr(JWT, "ACCESS")
        True
    """

    ACCESS: Final[str] = "access"
    REFRESH: Final[str] = "refresh"
    HS256: Final[str] = "HS256"
    HS384: Final[str] = "HS384"
    HS512: Final[str] = "HS512"
    RS256: Final[str] = "RS256"
    SUBJECT_CLAIM: Final[str] = "sub"
    TYPE_CLAIM: Final[str] = "type"
    TENANT_CLAIM: Final[str] = "tenant_urn"
    SESSION_CLAIM: Final[str] = "session_urn"
    SCOPES_CLAIM: Final[str] = "scopes"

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
        return "JWT"
