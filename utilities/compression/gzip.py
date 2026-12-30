"""Provide reusable gzip operations.

Import GzipUtility from utilities.compression.gzip.

Class:
    GzipUtility: Provide reusable gzip operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.compression.gzip import GzipUtility
    >>> hasattr(GzipUtility, "QUALITY")
    True
"""

import gzip
import zlib

from constants.middleware.compression import Compression
from utilities.compression.abstraction import ICompressionUtility


class GzipUtility(ICompressionUtility):
    """Provide reusable gzip operations.

    Attributes:
        QUALITY (Any): Default compression quality used when no override is supplied.
        entity (str): Name used to identify the component within its layer.

    Methods:
        compress_now(data, quality=...) (bytes): Compress the payload synchronously with the requested quality.
        decompress_now(data, limit=...) (bytes): Return decompress now for GzipUtility.

    Example:
        >>> from utilities.compression.gzip import GzipUtility
        >>> hasattr(GzipUtility, "QUALITY")
        True
    """

    QUALITY = Compression.GZIP_LEVEL

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.GZIP_LEVEL) -> bytes:
        # Without a time in it, the same data always gives the same bytes.
        """Compress the payload synchronously with the requested quality.

        Args:
            data (bytes): Input data for this operation.
            quality (int): Quality.

        Returns:
            bytes: Compress now result for GzipUtility.

        Raises:
            None.
        """
        return gzip.compress(data, compresslevel=quality, mtime=0)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Return decompress now for GzipUtility.

        Args:
            data (bytes): Input data for this operation.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Decompress now result for GzipUtility.

        Raises:
            None.
        """
        parts, left = [], data
        room = limit
        # A gzip body may hold several parts, one after the other.
        while left:
            reader = zlib.decompressobj(wbits=31)
            try:
                part = reader.decompress(left, room + 1)
            except zlib.error:
                raise cls.broken() from None
            if len(part) > room:
                raise cls.too_large(limit)
            if not reader.eof:
                raise cls.broken()
            parts.append(part)
            room -= len(part)
            left = reader.unused_data
        if not parts:
            raise cls.broken()
        return b"".join(parts)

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
        return "GzipUtility"
