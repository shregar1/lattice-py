"""Report a HTTP failure.

Import HTTPException from constants.layer.exception.

Class:
    HTTPException: Report a HTTP failure.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.exception import HTTPException
    >>> hasattr(HTTPException, "SERVICE_UNAVAILABLE")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class HTTPException(ILayerConstant):
    """Report a HTTP failure.

    Attributes:
        SERVICE_UNAVAILABLE (str): Named value for service unavailable.
        BAD_GATEWAY (Final[str]): Named value for bad gateway.
        BAD_INPUT (Final[str]): Named value for bad input.
        CONFLICT (Final[str]): Named value for conflict.
        FORBIDDEN (Final[str]): Named value for forbidden.
        NOT_FOUND (Final[str]): Named value for not found.
        PAYLOAD_TOO_LARGE (Final[str]): Named value for payload too large.
        TOO_MANY_REQUESTS (Final[str]): Named value for too many requests.
        UNAUTHORIZED (Final[str]): Named value for unauthorized.
        UNPROCESSABLE_ENTITY (Final[str]): Named value for unprocessable entity.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.exception import HTTPException
        >>> hasattr(HTTPException, "SERVICE_UNAVAILABLE")
        True
    """

    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    BAD_GATEWAY: Final[str] = "BAD_GATEWAY"
    BAD_INPUT: Final[str] = "BAD_INPUT"
    CONFLICT: Final[str] = "CONFLICT"
    FORBIDDEN: Final[str] = "FORBIDDEN"
    NOT_FOUND: Final[str] = "NOT_FOUND"
    PAYLOAD_TOO_LARGE: Final[str] = "PAYLOAD_TOO_LARGE"
    TOO_MANY_REQUESTS: Final[str] = "TOO_MANY_REQUESTS"
    UNAUTHORIZED: Final[str] = "UNAUTHORIZED"
    UNPROCESSABLE_ENTITY: Final[str] = "UNPROCESSABLE_ENTITY"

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
