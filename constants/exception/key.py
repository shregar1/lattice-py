from typing import Final

from constants.exception.abstraction import IExceptionConstant


class ExceptionKey(IExceptionConstant):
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
        return "ExceptionKey"
