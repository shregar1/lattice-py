from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant
from dtos.middleware.rate_limit import RateLimitDTO


class WebSocketLimit(IMiddlewareConstant):
    MAX_MESSAGE_BYTES: Final[int] = 1024 * 1024
    # Messages one connection may send.
    MESSAGES: Final[RateLimitDTO] = RateLimitDTO(requests=60, window_seconds=10)

    # A browser cannot set headers on a WebSocket. The reference and device id may come in the query string.
    REFERENCE_PARAM: Final[str] = "reference_urn"
    DEVICE_PARAM: Final[str] = "device_id"
    # The access token may come as a subprotocol: new WebSocket(url, ["bearer", token]).
    TOKEN_PROTOCOL: Final[str] = "bearer"

    @property
    def entity(self) -> str:
        return "WebSocketLimit"


class WebSocketClose(IMiddlewareConstant):
    POLICY_VIOLATION: Final[int] = 1008
    MESSAGE_TOO_BIG: Final[int] = 1009
    INTERNAL_ERROR: Final[int] = 1011

    @property
    def entity(self) -> str:
        return "WebSocketClose"
