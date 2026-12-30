"""Define the supported values for middleware header.

Import MiddlewareHeader from constants.middleware.header.

Class:
    MiddlewareHeader: Define the supported values for middleware header.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.header import MiddlewareHeader
    >>> hasattr(MiddlewareHeader, "TRANSACTION_URN")
    True
"""

from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class MiddlewareHeader(IMiddlewareConstant):
    """Define the supported values for middleware header.

    Attributes:
        TRANSACTION_URN (Final[str]): Named value for transaction urn.
        REFERENCE_URN (Final[str]): Named value for reference urn.
        REQUEST_ID (Final[str]): Named value for request id.
        DEVICE_ID (Final[str]): Named value for device id.
        RESPONSE_TIME (Final[str]): Named value for response time.
        RATE_LIMIT_LIMIT (Final[str]): Named value for rate limit limit.
        RATE_LIMIT_REMAINING (Final[str]): Named value for rate limit remaining.
        RATE_LIMIT_RESET (Final[str]): Named value for rate limit reset.
        RETRY_AFTER (Final[str]): Named value for retry after.
        CLIENT_PUBLIC_KEY (Final[str]): Named value for client public key.
        CACHE (Final[str]): Named value for cache.
        SECURITY (Final[tuple[tuple[str, str], ...]]): Named value for security.
        STRICT_TRANSPORT_SECURITY (Final[tuple[str, str]]): Named value for strict transport security.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.header import MiddlewareHeader
        >>> hasattr(MiddlewareHeader, "TRANSACTION_URN")
        True
    """

    TRANSACTION_URN: Final[str] = "x-transaction-urn"
    REFERENCE_URN: Final[str] = "x-reference-urn"
    REQUEST_ID: Final[str] = "x-request-id"
    DEVICE_ID: Final[str] = "x-device-id"
    RESPONSE_TIME: Final[str] = "x-response-time"
    RATE_LIMIT_LIMIT: Final[str] = "x-ratelimit-limit"
    RATE_LIMIT_REMAINING: Final[str] = "x-ratelimit-remaining"
    RATE_LIMIT_RESET: Final[str] = "x-ratelimit-reset"
    RETRY_AFTER: Final[str] = "retry-after"
    CLIENT_PUBLIC_KEY: Final[str] = "x-client-public-key"
    CACHE: Final[str] = "x-cache"

    SECURITY: Final[tuple[tuple[str, str], ...]] = (
        ("x-content-type-options", "nosniff"),
        ("x-frame-options", "DENY"),
        ("referrer-policy", "no-referrer"),
    )
    # Sent over HTTPS only.
    STRICT_TRANSPORT_SECURITY: Final[tuple[str, str]] = (
        "strict-transport-security",
        "max-age=31536000; includeSubDomains",
    )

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
        return "MiddlewareHeader"
