from typing import Final

from constants.abstraction import IConstant
from constants.http import HTTPHeader, HTTPMethod


class CORS(IConstant):
    # Used while developing only.
    DEFAULT_ORIGINS: Final[tuple[str, ...]] = (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    )
    ALLOW_METHODS: Final[tuple[str, ...]] = (
        HTTPMethod.GET,
        HTTPMethod.POST,
        HTTPMethod.PUT,
        HTTPMethod.PATCH,
        HTTPMethod.DELETE,
        HTTPMethod.OPTIONS,
    )
    ALLOW_HEADERS: Final[tuple[str, ...]] = (
        HTTPHeader.AUTHORIZATION,
        HTTPHeader.CONTENT_TYPE,
        HTTPHeader.ACCEPT,
        HTTPHeader.IF_NONE_MATCH,
        HTTPHeader.IDEMPOTENCY_KEY,
        HTTPHeader.X_REQUEST_ID,
        HTTPHeader.X_REFERENCE_ID,
        HTTPHeader.X_DEVICE_FINGERPRINT,
    )
    ALLOW_CREDENTIALS: Final[bool] = True

    @property
    def entity(self) -> str:
        return "CORS"
