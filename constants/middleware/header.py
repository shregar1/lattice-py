from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class MiddlewareHeader(IMiddlewareConstant):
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
        return "MiddlewareHeader"
