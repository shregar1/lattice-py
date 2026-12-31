"""Define the supported values for compression.

Import Compression from constants.middleware.compression.

Class:
    Compression: Define the supported values for compression.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.compression import Compression
    >>> hasattr(Compression, "QUALITY")
    True
"""

from types import MappingProxyType
from typing import Final

from constants.encoding.content_encoding import ContentEncoding
from constants.http.status import HTTPStatus
from constants.layer.utility import Utility
from constants.middleware.abstraction import IMiddlewareConstant


class Compression(IMiddlewareConstant):
    # From 0 to 11. Higher is smaller but much slower, and answers are compressed on every call.
    """Define the supported values for compression.

    Attributes:
        DEFAULT (str): Enabled encodings in server preference order.
        PROVIDERS (MappingProxyType): Map HTTP wire names to utility factory keys.
        ZSTD_LEVEL (int): Zstandard compression level.
        QUALITY (Final[int]): Default compression quality used when no override is supplied.
        GZIP_LEVEL (Final[int]): Named value for gzip level.
        MAXIMUM_BYTES (Final[int]): Named value for maximum bytes.
        MINIMUM_BYTES (Final[int]): Named value for minimum bytes.
        BACKGROUND_BYTES (Final[int]): Named value for background bytes.
        TEXT_ENDINGS (Final[tuple[str, ...]]): Named value for text endings.
        STREAMED_TYPES (Final[frozenset[str]]): Named value for streamed types.
        SKIPPED_STATUSES (Final[frozenset[int]]): Named value for skipped statuses.
        entity (str): Name used to identify the component within its layer.

    Methods:
        order(algorithms, minimum_bytes) (tuple[str, ...]): Validate the configured server preference.

    Example:
        >>> from constants.middleware.compression import Compression
        >>> hasattr(Compression, "QUALITY")
        True
    """

    DEFAULT: Final[str] = "br,gzip"
    PROVIDERS = MappingProxyType(
        {
            ContentEncoding.BR: Utility.BROTLI,
            ContentEncoding.GZIP: Utility.GZIP,
            ContentEncoding.ZSTD: Utility.ZSTD,
        }
    )
    ZSTD_LEVEL: Final[int] = 3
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

    @classmethod
    def order(cls, algorithms: str, minimum_bytes: int) -> tuple[str, ...]:
        """Validate the configuration before accepting any requests.

        Args:
            algorithms (str): Ordered comma-separated HTTP codings, off or identity.
            minimum_bytes (int): Smallest buffered response size to compress.

        Returns:
            tuple[str, ...]: Distinct supported codings in order, or empty when disabled.

        Raises:
            ValueError: The configuration has an invalid threshold or provider list.
        """
        if type(minimum_bytes) is not int or minimum_bytes < 0:
            raise ValueError("HTTP_COMPRESSION_MIN_BYTES must be a non-negative integer")
        names = (
            tuple(name.strip().lower() for name in algorithms.split(","))
            if isinstance(algorithms, str)
            else ()
        )
        if names in (("off",), (ContentEncoding.IDENTITY,)):
            return ()
        if not names or len(names) != len(set(names)) or any(name not in cls.PROVIDERS for name in names):
            raise ValueError(
                "HTTP_COMPRESSION requires off, identity or a unique ordered list of br,gzip,zstd"
            )
        return names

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
        return "Compression"
