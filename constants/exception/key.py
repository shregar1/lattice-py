"""Define the supported values for exception key.

Import ExceptionKey from constants.exception.key.

Class:
    ExceptionKey: Define the supported values for exception key.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.exception.key import ExceptionKey
    >>> hasattr(ExceptionKey, "BAD_INPUT")
    True
"""

from typing import Final

from constants.exception.abstraction import IExceptionConstant


class ExceptionKey(IExceptionConstant):
    """Define the supported values for exception key.

    Attributes:
        BAD_INPUT (Final[str]): Named value for bad input.
        NOT_FOUND (Final[str]): Named value for not found.
        UNAUTHORIZED (Final[str]): Named value for unauthorized.
        UNAUTHENTICATED (Final[str]): Named value for unauthenticated.
        FORBIDDEN (Final[str]): Named value for forbidden.
        METHOD_NOT_ALLOWED (Final[str]): Named value for method not allowed.
        CONFLICT (Final[str]): Named value for conflict.
        PAYLOAD_TOO_LARGE (Final[str]): Named value for payload too large.
        UNSUPPORTED_MEDIA_TYPE (Final[str]): Named value for unsupported media type.
        VALIDATION_ERROR (Final[str]): Named value for validation error.
        UNPROCESSABLE_ENTITY (Final[str]): Named value for unprocessable entity.
        TOO_MANY_REQUESTS (Final[str]): Named value for too many requests.
        INTERNAL_SERVER_ERROR (Final[str]): Named value for internal server error.
        BAD_GATEWAY (Final[str]): Named value for bad gateway.
        SERVICE_UNAVAILABLE (Final[str]): Named value for service unavailable.
        GATEWAY_TIMEOUT (Final[str]): Named value for gateway timeout.
        REQUEST_TIMEOUT (Final[str]): Named value for request timeout.
        DATABASE_TIMEOUT (Final[str]): Named value for database timeout.
        CONNECTION_FAILURE (Final[str]): Named value for connection failure.
        DUPLICATE_KEY (Final[str]): Named value for duplicate key.
        CONSTRAINT_VIOLATION (Final[str]): Named value for constraint violation.
        CONCURRENCY_CONFLICT (Final[str]): Named value for concurrency conflict.
        MALICIOUS_INPUT_DETECTED (Final[str]): Named value for malicious input detected.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.exception.key import ExceptionKey
        >>> hasattr(ExceptionKey, "BAD_INPUT")
        True
    """

    BAD_INPUT: Final[str] = "BAD_INPUT"
    NOT_FOUND: Final[str] = "NOT_FOUND"
    UNAUTHORIZED: Final[str] = "UNAUTHORIZED"
    UNAUTHENTICATED: Final[str] = "UNAUTHENTICATED"
    FORBIDDEN: Final[str] = "FORBIDDEN"
    METHOD_NOT_ALLOWED: Final[str] = "METHOD_NOT_ALLOWED"
    CONFLICT: Final[str] = "CONFLICT"
    PAYLOAD_TOO_LARGE: Final[str] = "PAYLOAD_TOO_LARGE"
    UNSUPPORTED_MEDIA_TYPE: Final[str] = "UNSUPPORTED_MEDIA_TYPE"
    VALIDATION_ERROR: Final[str] = "VALIDATION_ERROR"
    UNPROCESSABLE_ENTITY: Final[str] = "UNPROCESSABLE_ENTITY"
    TOO_MANY_REQUESTS: Final[str] = "TOO_MANY_REQUESTS"
    INTERNAL_SERVER_ERROR: Final[str] = "INTERNAL_SERVER_ERROR"
    BAD_GATEWAY: Final[str] = "BAD_GATEWAY"
    SERVICE_UNAVAILABLE: Final[str] = "SERVICE_UNAVAILABLE"
    GATEWAY_TIMEOUT: Final[str] = "GATEWAY_TIMEOUT"
    REQUEST_TIMEOUT: Final[str] = "REQUEST_TIMEOUT"
    DATABASE_TIMEOUT: Final[str] = "DATABASE_TIMEOUT"
    CONNECTION_FAILURE: Final[str] = "CONNECTION_FAILURE"
    DUPLICATE_KEY: Final[str] = "DUPLICATE_KEY"
    CONSTRAINT_VIOLATION: Final[str] = "CONSTRAINT_VIOLATION"
    CONCURRENCY_CONFLICT: Final[str] = "CONCURRENCY_CONFLICT"
    MALICIOUS_INPUT_DETECTED: Final[str] = "MALICIOUS_INPUT_DETECTED"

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
        return "ExceptionKey"
