from typing import Final

from constants.http.status import HTTPStatus
from constants.middleware.abstraction import IMiddlewareConstant


class Compression(IMiddlewareConstant):
    # From 0 to 11. Higher is smaller but much slower, and answers are compressed on every call.
    QUALITY: Final[int] = 4
    # From 0 to 9, in the same way.
    GZIP_LEVEL: Final[int] = 6
    # What a compressed body may unpack to at most.
    MAXIMUM_BYTES: Final[int] = 10 * 1024 * 1024
    # Below this the answer fits in one packet either way.
    MINIMUM_BYTES: Final[int] = 1024
    # From this size on, compressing would hold up the other requests.
    BACKGROUND_BYTES: Final[int] = 64 * 1024
    TEXT_ENDINGS: Final[tuple[str, ...]] = ("/json", "+json", "/xml", "+xml", "/javascript")
    STREAMED_TYPES: Final[frozenset[str]] = frozenset({"text/event-stream"})
    SKIPPED_STATUSES: Final[frozenset[int]] = frozenset(
        {HTTPStatus.NO_CONTENT, HTTPStatus.PARTIAL_CONTENT, HTTPStatus.NOT_MODIFIED}
    )

    @property
    def entity(self) -> str:
        return "Compression"
