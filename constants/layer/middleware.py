"""Define the supported values for middleware.

Import Middleware from constants.layer.middleware.

Class:
    Middleware: Define the supported values for middleware.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.middleware import Middleware
    >>> hasattr(Middleware, "COMPRESSION")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Middleware(ILayerConstant):
    """Define the supported values for middleware.

    Attributes:
        COMPRESSION (str): Named value for compression.
        HTTP_CONCURRENCY (str): HTTP request admission.
        UPLOAD_CONCURRENCY (str): Named value for upload concurrency.
        PATH (str): Named value for path.
        MONITORING (str): Named value for monitoring.
        AGENT_ACCESS (Final[str]): Named value for agent access.
        BLACKLIST (Final[str]): Named value for blacklist.
        CONDITIONAL_CACHE (Final[str]): Named value for conditional cache.
        ECDH_DECRYPTION (Final[str]): Named value for ecdh decryption.
        EXCEPTION (Final[str]): Named value for exception.
        INJECTION_VALIDATION (Final[str]): Named value for injection validation.
        JWT_AUTHENTICATION (Final[str]): Named value for jwt authentication.
        PAYLOAD_SIZE (Final[str]): Named value for payload size.
        PII_REDACTION (Final[str]): Named value for pii redaction.
        RATE_LIMIT (Final[str]): Named value for rate limit.
        REQUEST_CONTEXT (Final[str]): Named value for request context.
        SECRET_LEAK (Final[str]): Named value for secret leak.
        SECURITY_HEADERS (Final[str]): Named value for security headers.
        STAFF_ACCESS_LOG (Final[str]): Named value for staff access log.
        TRANSACTION_LOG (Final[str]): Named value for transaction log.
        WEBSOCKET_CONTEXT (Final[str]): Named value for websocket context.
        WEBSOCKET_EXCEPTION (Final[str]): Named value for websocket exception.
        WEBSOCKET_MESSAGE (Final[str]): Named value for websocket message.
        WEBSOCKET_ORIGIN (Final[str]): Named value for websocket origin.
        WHITELIST (Final[str]): Named value for whitelist.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.middleware import Middleware
        >>> hasattr(Middleware, "COMPRESSION")
        True
    """

    COMPRESSION = "COMPRESSION"
    HTTP_CONCURRENCY = "HTTP_CONCURRENCY"
    UPLOAD_CONCURRENCY = "UPLOAD_CONCURRENCY"
    PATH = "PATH"
    MONITORING = "MONITORING"

    AGENT_ACCESS: Final[str] = "AGENT_ACCESS"
    BLACKLIST: Final[str] = "BLACKLIST"
    CONDITIONAL_CACHE: Final[str] = "CONDITIONAL_CACHE"
    ECDH_DECRYPTION: Final[str] = "ECDH_DECRYPTION"
    EXCEPTION: Final[str] = "EXCEPTION"
    INJECTION_VALIDATION: Final[str] = "INJECTION_VALIDATION"
    JWT_AUTHENTICATION: Final[str] = "JWT_AUTHENTICATION"
    PAYLOAD_SIZE: Final[str] = "PAYLOAD_SIZE"
    PII_REDACTION: Final[str] = "PII_REDACTION"
    RATE_LIMIT: Final[str] = "RATE_LIMIT"
    REQUEST_CONTEXT: Final[str] = "REQUEST_CONTEXT"
    SECRET_LEAK: Final[str] = "SECRET_LEAK"
    SECURITY_HEADERS: Final[str] = "SECURITY_HEADERS"
    STAFF_ACCESS_LOG: Final[str] = "STAFF_ACCESS_LOG"
    TRANSACTION_LOG: Final[str] = "TRANSACTION_LOG"
    WEBSOCKET_CONTEXT: Final[str] = "WEBSOCKET_CONTEXT"
    WEBSOCKET_EXCEPTION: Final[str] = "WEBSOCKET_EXCEPTION"
    WEBSOCKET_MESSAGE: Final[str] = "WEBSOCKET_MESSAGE"
    WEBSOCKET_ORIGIN: Final[str] = "WEBSOCKET_ORIGIN"
    WHITELIST: Final[str] = "WHITELIST"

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
