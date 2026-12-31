"""Encode Zstandard responses and bound the size of decoded payloads.

Import ZstdUtility from utilities.compression.zstd.

Class:
    ZstdUtility: Use Python's native Zstandard implementation or the older runtime adapter.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.compression.zstd import ZstdUtility
    >>> ZstdUtility.QUALITY
    3
"""

from functools import cache
from typing import Any

from constants.middleware.compression import Compression
from utilities.compression.abstraction import ICompressionUtility


class ZstdUtility(ICompressionUtility):
    """Handle a single Zstandard frame with a bounded output size.

    Attributes:
        QUALITY (int): Default response compression level.

    Methods:
        backend() (Any): Resolve the codec when enabled at startup.
        compress_now(data, quality=...) (bytes): Compress one frame.
        decompress_now(data, limit=...) (bytes): Decode one bounded frame.

    Example:
        >>> from utilities.compression.zstd import ZstdUtility
        >>> ZstdUtility.QUALITY
        3
    """

    QUALITY = Compression.ZSTD_LEVEL

    @staticmethod
    @cache
    def backend() -> Any:
        """Load Zstandard only for applications that enable it.

        Args:
            None.

        Returns:
            Any: A codec module exposing compress and ZstdError.

        Raises:
            ValueError: This Python installation has no Zstandard codec.
        """
        try:
            from compression import zstd

            return zstd
        except ImportError:
            try:
                import zstandard

                return zstandard
            except ImportError:
                raise ValueError(
                    "HTTP_COMPRESSION=zstd requires Python 3.14 with Zstandard or zstandard"
                ) from None

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.ZSTD_LEVEL) -> bytes:
        """Compress one independent frame.

        Args:
            data (bytes): Original response.
            quality (int): Compression level.

        Returns:
            bytes: Encoded frame.

        Raises:
            ValueError: Zstandard support is unavailable.
        """
        return ZstdUtility.backend().compress(data, level=quality)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Reject trailing frames, damaged input and oversized output.

        Args:
            data (bytes): Encoded frame.
            limit (int): Maximum decoded bytes.

        Returns:
            bytes: Decoded payload.

        Raises:
            BadInputException: Invalid frame.
            PayloadTooLargeException: Decoding would exceed the limit.
        """
        codec = cls.backend()
        if limit < 0:
            raise cls.too_large(limit)
        try:
            if hasattr(codec, "frame_content_size"):
                # zstandard only honors max_output_size for frames of unknown size.
                if codec.frame_content_size(data) > limit:
                    raise cls.too_large(limit)
                decoded = codec.ZstdDecompressor().decompress(
                    data, max_output_size=limit + 1, allow_extra_data=False
                )
            else:
                reader = codec.ZstdDecompressor()
                decoded = reader.decompress(data, max_length=limit + 1)
                if len(decoded) <= limit and (not reader.eof or reader.unused_data):
                    raise cls.broken()
        except codec.ZstdError:
            raise cls.broken() from None
        if len(decoded) > limit:
            raise cls.too_large(limit)
        return decoded

    @property
    def entity(self) -> str:
        """Identify this utility.

        Args:
            None.

        Returns:
            str: Provider name.

        Raises:
            None.
        """
        return "ZstdUtility"
