"""Define the supported values for exception message.

Import ExceptionMessage from constants.exception.message.

Class:
    ExceptionMessage: Define the supported values for exception message.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.exception.message import ExceptionMessage
    >>> hasattr(ExceptionMessage, "BAD_INPUT")
    True
"""

from typing import Final

from constants.exception.abstraction import IExceptionConstant


class ExceptionMessage(IExceptionConstant):
    """Define the supported values for exception message.

    Attributes:
        BAD_INPUT (Final[str]): Named value for bad input.
        NOT_FOUND (Final[str]): Named value for not found.
        UNAUTHORIZED (Final[str]): Named value for unauthorized.
        INVALID_CREDENTIALS (Final[str]): Named value for invalid credentials.
        UNAUTHENTICATED (Final[str]): Named value for unauthenticated.
        FORBIDDEN (Final[str]): Named value for forbidden.
        METHOD_NOT_ALLOWED (Final[str]): Named value for method not allowed.
        CONFLICT (Final[str]): Named value for conflict.
        VALIDATION_ERROR (Final[str]): Named value for validation error.
        INTERNAL_SERVER_ERROR (Final[str]): Named value for internal server error.
        UNSUPPORTED_MEDIA_TYPE (Final[str]): Named value for unsupported media type.
        PAYLOAD_TOO_LARGE (Final[str]): Named value for payload too large.
        MULTIPART_BOUNDARY_TOO_LONG (Final[str]): Named value for multipart boundary too long.
        UNPROCESSABLE_ENTITY (Final[str]): Named value for unprocessable entity.
        TOO_MANY_REQUESTS (Final[str]): Named value for too many requests.
        BAD_GATEWAY (Final[str]): Named value for bad gateway.
        SERVICE_UNAVAILABLE (Final[str]): Named value for service unavailable.
        REQUEST_TIMEOUT (Final[str]): Named value for request timeout.
        DATABASE_TIMEOUT (Final[str]): Named value for database timeout.
        GATEWAY_TIMEOUT (Final[str]): Named value for gateway timeout.
        CONNECTION_FAILURE (Final[str]): Named value for connection failure.
        DUPLICATE_KEY (Final[str]): Named value for duplicate key.
        CONSTRAINT_VIOLATION (Final[str]): Named value for constraint violation.
        STILL_IN_USE (Final[str]): Named value for still in use.
        CONCURRENCY_CONFLICT (Final[str]): Named value for concurrency conflict.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.exception.message import ExceptionMessage
        >>> hasattr(ExceptionMessage, "BAD_INPUT")
        True
    """

    BAD_INPUT: Final[str] = "Bad input"
    NOT_FOUND: Final[str] = "Resource not found"
    UNAUTHORIZED: Final[str] = "Authorization required"
    INVALID_CREDENTIALS: Final[str] = "Invalid credentials"
    UNAUTHENTICATED: Final[str] = "Authentication required"
    FORBIDDEN: Final[str] = "Access forbidden"
    METHOD_NOT_ALLOWED: Final[str] = "HTTP method not allowed for requested endpoint"
    CONFLICT: Final[str] = "Resource state conflict"
    VALIDATION_ERROR: Final[str] = "Validation error"
    INTERNAL_SERVER_ERROR: Final[str] = "An internal server error occurred"
    UNSUPPORTED_MEDIA_TYPE: Final[str] = "Unsupported media type in Content-Type header"
    PAYLOAD_TOO_LARGE: Final[str] = "Request payload exceeds maximum allowed size"
    MULTIPART_BOUNDARY_TOO_LONG: Final[str] = "The multipart boundary in Content-Type is too long"
    UNPROCESSABLE_ENTITY: Final[str] = "Unprocessable entity payload"
    TOO_MANY_REQUESTS: Final[str] = "Rate limit exceeded"
    BAD_GATEWAY: Final[str] = "Bad gateway response from upstream server"
    SERVICE_UNAVAILABLE: Final[str] = "Service temporarily unavailable"
    REQUEST_TIMEOUT: Final[str] = "Request timed out"
    DATABASE_TIMEOUT: Final[str] = "Database operation timed out"
    GATEWAY_TIMEOUT: Final[str] = "Gateway timeout"
    CONNECTION_FAILURE: Final[str] = "Upstream connection failure"
    DUPLICATE_KEY: Final[str] = "Duplicate key constraint violation"
    CONSTRAINT_VIOLATION: Final[str] = "Database constraint violation"
    STILL_IN_USE: Final[str] = "Other records still use this one. Delete them first"
    CONCURRENCY_CONFLICT: Final[str] = "Resource modified by another request"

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
        return "ExceptionMessage"
