from typing import Final

from constants.middleware.abstraction import IMiddlewareConstant


class ConditionalCache(IMiddlewareConstant):
    MAX_AGE_SECONDS: Final[int] = 60
    MAX_ENTRIES: Final[int] = 500
    MAX_BODY_BYTES: Final[int] = 1024 * 1024
    # A request with any of these is signed in, so its response is never stored.
    PRIVATE_HEADERS: Final[tuple[str, ...]] = ("authorization", "cookie", "x-api-key")
    VARY_HEADERS: Final[tuple[str, ...]] = ("host", "accept", "accept-encoding", "accept-language", "origin")

    @property
    def entity(self) -> str:
        return "ConditionalCache"
