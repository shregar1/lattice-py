"""Provide reusable payload compression operations.

Import PayloadCompressionUtility from utilities.compression.payload.

Class:
    PayloadCompressionUtility: Provide reusable payload compression operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.compression.payload import PayloadCompressionUtility
    >>> hasattr(PayloadCompressionUtility, "QUALITY")
    True
"""

from typing import ClassVar

from constants.encoding.content_encoding import ContentEncoding
from constants.middleware.compression import Compression
from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.compression.abstraction import ICompressionUtility
from utilities.compression.brotli import BrotliUtility
from utilities.compression.gzip import GzipUtility


# Picks the way to compress that the other side understands.
class PayloadCompressionUtility(ICompressionUtility):
    """Provide reusable payload compression operations.

    Attributes:
        QUALITY (Any): Default compression quality used when no override is supplied.
        KINDS (ClassVar[dict[str, type[ICompressionUtility]]]): Named value for kinds.
        entity (str): Name used to identify the component within its layer.

    Methods:
        choose(accept) (str | None): Choose payload compression utility.
        pack(data, accept) (tuple[bytes, str | None]): Pack payload compression utility.
        unpack(data, encoding, limit=...) (bytes): Unpack payload compression utility.
        compress_now(data, quality=...) (bytes): Compress the payload synchronously with the requested quality.
        decompress_now(data, limit=...) (bytes): Return decompress now for PayloadCompressionUtility.

    Example:
        >>> from utilities.compression.payload import PayloadCompressionUtility
        >>> hasattr(PayloadCompressionUtility, "QUALITY")
        True
    """

    QUALITY = Compression.QUALITY
    # The first one wins where a client likes both equally.
    KINDS: ClassVar[dict[str, type[ICompressionUtility]]] = {
        ContentEncoding.BR: BrotliUtility,
        ContentEncoding.GZIP: GzipUtility,
    }

    # From the Accept-Encoding headers. None: send it as it is.
    @classmethod
    def choose(cls, accept: list[str]) -> str | None:
        """Choose payload compression utility.

        Args:
            accept (list[str]): Accept.

        Returns:
            str | None: Best returned to the caller.

        Raises:
            None.
        """
        weights = cls._weights(accept)
        best, best_weight = None, 0.0
        for kind in cls.KINDS:
            # "*" stands for every kind that is not named.
            weight = weights.get(kind, weights.get("*", 0.0))
            if weight > best_weight:
                best, best_weight = kind, weight
        return best

    # The body to send and its Content-Encoding. Small data, and data that does not get
    # smaller, stays as it is.
    @classmethod
    async def pack(cls, data: bytes, accept: list[str]) -> tuple[bytes, str | None]:
        """Pack payload compression utility.

        Args:
            data (bytes): Input data for this operation.
            accept (list[str]): Accept.

        Returns:
            tuple[bytes, str | None]: Pack result for PayloadCompressionUtility.

        Raises:
            None.
        """
        kind = cls.choose(accept)
        if kind is None or len(data) < Compression.MINIMUM_BYTES:
            return data, None
        packed = await cls.KINDS[kind].compress(data)
        return (packed, kind) if len(packed) < len(data) else (data, None)

    @classmethod
    async def unpack(cls, data: bytes, encoding: str | None, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Unpack payload compression utility.

        Args:
            data (bytes): Input data for this operation.
            encoding (str | None): Encoding.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Unpack result for PayloadCompressionUtility.

        Raises:
            BadInputException: This content encoding is not supported.
        """
        kind = (encoding or ContentEncoding.IDENTITY).strip().lower()
        if kind == ContentEncoding.IDENTITY:
            if len(data) > limit:
                raise cls.too_large(limit)
            return data
        if kind not in cls.KINDS:
            raise ExceptionDependency.create(BadInputException, "This content encoding is not supported")
        return await cls.KINDS[kind].decompress(data, limit)

    @staticmethod
    def _weights(accept: list[str]) -> dict[str, float]:
        """Return weights for PayloadCompressionUtility.

        Args:
            accept (list[str]): Accept.

        Returns:
            dict[str, float]: Weights returned to the caller.

        Raises:
            None.
        """
        weights: dict[str, float] = {}
        for choice in ",".join(accept).lower().split(","):
            name, *options = (part.strip() for part in choice.split(";"))
            if not name:
                continue
            weight = 1.0
            for option in options:
                key, _, value = option.partition("=")
                if key.strip() == "q":
                    try:
                        weight = float(value)
                    except ValueError:
                        weight = 0.0
            weights[name] = weight if 0 <= weight <= 1 else 0.0
        return weights

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.QUALITY) -> bytes:
        """Compress the payload synchronously with the requested quality.

        Args:
            data (bytes): Input data for this operation.
            quality (int): Quality.

        Returns:
            bytes: Compress now result for PayloadCompressionUtility.

        Raises:
            None.
        """
        return BrotliUtility.compress_now(data, quality)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Return decompress now for PayloadCompressionUtility.

        Args:
            data (bytes): Input data for this operation.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Decompress now result for PayloadCompressionUtility.

        Raises:
            None.
        """
        return BrotliUtility.decompress_now(data, limit)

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
        return "PayloadCompressionUtility"
