from typing import Final

from constants.layer.abstraction import ILayerConstant


class HTTPException(ILayerConstant):
    BAD_GATEWAY: Final[str] = "BAD_GATEWAY"
    BAD_INPUT: Final[str] = "BAD_INPUT"
    CONFLICT: Final[str] = "CONFLICT"
    FORBIDDEN: Final[str] = "FORBIDDEN"
    NOT_FOUND: Final[str] = "NOT_FOUND"
    PAYLOAD_TOO_LARGE: Final[str] = "PAYLOAD_TOO_LARGE"
    TOO_MANY_REQUESTS: Final[str] = "TOO_MANY_REQUESTS"
    UNAUTHORIZED: Final[str] = "UNAUTHORIZED"
    UNPROCESSABLE_ENTITY: Final[str] = "UNPROCESSABLE_ENTITY"

    @property
    def entity(self) -> str:
        return type(self).__name__
