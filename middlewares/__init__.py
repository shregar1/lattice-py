"""Expose the public interface of middlewares.

Import shared names from middlewares and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for middlewares.
    exception.py: Apply exception policy to the request lifecycle.

Example:
    >>> from middlewares import AgentAccessMiddleware
    >>> AgentAccessMiddleware is not None
    True
"""

from middlewares.abstraction import IMiddleware
from middlewares.access import (
    AgentAccessMiddleware,
    BlacklistMiddleware,
    RateLimitMiddleware,
    WhitelistMiddleware,
)
from middlewares.auth import JWTAuthenticationMiddleware
from middlewares.encryption import ECDHDecryptionMiddleware
from middlewares.exception import ExceptionMiddleware
from middlewares.logging import StaffAccessLogMiddleware, TransactionLogMiddleware
from middlewares.request import (
    HTTPConcurrencyMiddleware,
    PathMiddleware,
    PayloadSizeMiddleware,
    RequestContextMiddleware,
    UploadConcurrencyMiddleware,
)
from middlewares.response import (
    CompressionMiddleware,
    ConditionalCacheMiddleware,
    SecurityHeadersMiddleware,
)
from middlewares.validation import (
    IValidationMiddleware,
    InjectionValidationMiddleware,
    PIIRedactionMiddleware,
    SecretLeakMiddleware,
)
from middlewares.websocket import (
    WebSocketContextMiddleware,
    WebSocketExceptionMiddleware,
    WebSocketMessageMiddleware,
    WebSocketOriginMiddleware,
)

__all__ = [
    "AgentAccessMiddleware",
    "BlacklistMiddleware",
    "CompressionMiddleware",
    "ConditionalCacheMiddleware",
    "ECDHDecryptionMiddleware",
    "ExceptionMiddleware",
    "HTTPConcurrencyMiddleware",
    "IMiddleware",
    "IValidationMiddleware",
    "InjectionValidationMiddleware",
    "JWTAuthenticationMiddleware",
    "PIIRedactionMiddleware",
    "PathMiddleware",
    "PayloadSizeMiddleware",
    "RateLimitMiddleware",
    "RequestContextMiddleware",
    "SecretLeakMiddleware",
    "SecurityHeadersMiddleware",
    "StaffAccessLogMiddleware",
    "TransactionLogMiddleware",
    "UploadConcurrencyMiddleware",
    "WebSocketContextMiddleware",
    "WebSocketExceptionMiddleware",
    "WebSocketMessageMiddleware",
    "WebSocketOriginMiddleware",
    "WhitelistMiddleware",
]
