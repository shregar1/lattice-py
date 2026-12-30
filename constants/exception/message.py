from typing import Final

from constants.exception.abstraction import IExceptionConstant


class ExceptionMessage(IExceptionConstant):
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
        return "ExceptionMessage"
