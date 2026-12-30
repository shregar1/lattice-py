from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class BlacklistType(IMiddlewareConstant):
    IP: Final[str] = "ip"
    DEVICE: Final[str] = "device"
    USER: Final[str] = "user"
    TENANT: Final[str] = "tenant"

    BEFORE_LOGIN: Final[tuple[str, ...]] = (IP, DEVICE)
    AFTER_LOGIN: Final[tuple[str, ...]] = (USER, TENANT)

    @property
    def entity(self) -> str:
        return "BlacklistType"


class Blacklist(IMiddlewareConstant):
    # A new block takes effect within this time.
    REFRESH_SECONDS: Final[int] = 30

    @property
    def entity(self) -> str:
        return "Blacklist"
