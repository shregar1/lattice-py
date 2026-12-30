"""Provide reusable brotli operations.

Import BrotliUtility from utilities.compression.brotli.

Class:
    BrotliUtility: Provide reusable brotli operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.compression.brotli import BrotliUtility
    >>> hasattr(BrotliUtility, "QUALITY")
    True
"""

import brotli

from constants.middleware.compression import Compression
from utilities.compression.abstraction import ICompressionUtility


class BrotliUtility(ICompressionUtility):
    """Provide reusable brotli operations.

    Attributes:
        QUALITY (Any): Default compression quality used when no override is supplied.
        entity (str): Name used to identify the component within its layer.

    Methods:
        compress_now(data, quality=...) (bytes): Compress the payload synchronously with the requested quality.
        decompress_now(data, limit=...) (bytes): Return decompress now for BrotliUtility.

    Example:
        >>> from utilities.compression.brotli import BrotliUtility
        >>> hasattr(BrotliUtility, "QUALITY")
        True
    """

    QUALITY = Compression.QUALITY

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.QUALITY) -> bytes:
        """Compress the payload synchronously with the requested quality.

        Args:
            data (bytes): Input data for this operation.
            quality (int): Quality.

        Returns:
            bytes: Compress now result for BrotliUtility.

        Raises:
            None.
        """
        return brotli.compress(data, quality=quality)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Return decompress now for BrotliUtility.

        Args:
            data (bytes): Input data for this operation.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Decompress now result for BrotliUtility.

        Raises:
            None.
        """
        reader = brotli.Decompressor()
        parts, total, left = [], 0, data
        try:
            while not reader.is_finished():
                part = reader.process(left, output_buffer_limit=limit + 1 - total)
                total += len(part)
                if total > limit:
                    raise cls.too_large(limit)
                if not part and not left:
                    raise cls.broken()
                parts.append(part)
                left = b""
        except brotli.error:
            raise cls.broken() from None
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
        return "BrotliUtility"
