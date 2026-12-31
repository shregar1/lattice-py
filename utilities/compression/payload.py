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

import re
from time import perf_counter
from typing import ClassVar
from urllib.request import parse_http_list

from constants.encoding.content_encoding import ContentEncoding
from constants.middleware.compression import Compression
from dependencies.exception import ExceptionDependency
from dependencies.utility import UtilityDependency
from exceptions.app import BadInputException
from utilities.compression.abstraction import ICompressionUtility
from utilities.compression.brotli import BrotliUtility
from utilities.compression.gzip import GzipUtility
from utilities.compression.zstd import ZstdUtility
from utilities.performance import record_compression


# Picks the way to compress that the other side understands.
class PayloadCompressionUtility(ICompressionUtility):
    """Provide reusable payload compression operations.

    Attributes:
        QUALITY (Any): Default compression quality used when no override is supplied.
        KINDS (ClassVar[dict[str, type[ICompressionUtility]]]): Named value for kinds.
        providers (dict): Factory-selected compression utilities in preference order.
        minimum_bytes (int): Minimum body size to compress when identity is allowed.
        entity (str): Name used to identify the component within its layer.

    Methods:
        negotiate(accept, order) (tuple[str | None, bool]): Choose a coding and check identity fallback.
        choose(accept) (str | None): Choose payload compression utility.
        encode(data, accept) (tuple | None): Negotiate bytes with the configured factory providers.
        pack(data, accept) (tuple[bytes, str | None]): Pack bytes with the default policy.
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
        ContentEncoding.ZSTD: ZstdUtility,
    }

    def __init__(
        self, algorithms: str = Compression.DEFAULT, minimum_bytes: int = Compression.MINIMUM_BYTES
    ) -> None:
        """Resolve the configured codecs once per application.

        Args:
            algorithms (str): Server preferences in descending tie-break order.
            minimum_bytes (int): Smallest buffered body worth compressing.

        Returns:
            None.

        Raises:
            ValueError: The configuration or a codec is unavailable.
        """
        order = Compression.order(algorithms, minimum_bytes)
        self.providers = {name: UtilityDependency(Compression.PROVIDERS[name]).get_class() for name in order}
        if ContentEncoding.ZSTD in self.providers:
            self.providers[ContentEncoding.ZSTD].backend()
        self.minimum_bytes = minimum_bytes

    @staticmethod
    def negotiate(accept: list[str], order: tuple[str, ...]) -> tuple[str | None, bool]:
        """Apply client weights first, with server order breaking ties.

        Args:
            accept (list[str]): All Accept-Encoding field values.
            order (tuple[str, ...]): Enabled server codings, most preferred first.

        Returns:
            tuple[str | None, bool]: Selected coding and whether identity is allowed.

        Raises:
            None.
        """
        weights: dict[str, float] = {}
        for item in parse_http_list(",".join(accept).lower()):
            name, _, params = item.strip().partition(";")
            name = name.strip()
            if not name:
                continue
            quality = 1.0
            if params:
                match = re.fullmatch(r"\s*q\s*=\s*(0(?:\.[0-9]{0,3})?|1(?:\.0{0,3})?)\s*", params)
                quality = float(match[1]) if match else 0.0
            # Never re-enable an explicitly refused coding from a duplicate field.
            weights[name] = min(quality, weights.get(name, 1.0))
        wildcard = weights.get("*", 0.0)
        identity = weights.get("identity", 1.0 if weights.get("*") != 0 else 0.0) > 0
        best, score = None, 0.0
        for name in order:
            quality = weights.get(name, wildcard)
            if quality > score:
                best, score = name, quality
        if weights.get("identity", 0.0) > score:
            best = None
        return best, identity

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
        return cls.negotiate(accept, tuple(Compression.DEFAULT.split(",")))[0]

    # The body to send and its Content-Encoding. Small data, and data that does not get
    # smaller, stays as it is.
    @classmethod
    async def pack(cls, data: bytes, accept: list[str]) -> tuple[bytes, str | None]:
        """Pack payload compression utility.

        Args:
            data (bytes): Input data for this operation.
            accept (list[str]): Accept.

        Returns:
            tuple[bytes, str | None]: Encoded bytes and the chosen coding.

        Raises:
            ValueError: No representation matches the request.
        """
        result = await cls().encode(data, accept)
        if result is None:
            raise ValueError("No acceptable response encoding")
        return result

    async def encode(self, data: bytes, accept: list[str]) -> tuple[bytes, str | None] | None:
        """Run the selected library codec and measure the bytes that will be sent.

        Args:
            data (bytes): Unencoded buffered body.
            accept (list[str]): All Accept-Encoding field values.

        Returns:
            tuple | None: Body and optional coding, or None when no representation is acceptable.

        Raises:
            None.
        """
        kind, identity = self.negotiate(accept, tuple(self.providers))
        if kind is None:
            return (data, None) if identity else None
        if identity and len(data) < self.minimum_bytes:
            return data, None
        started = perf_counter()
        packed = await self.providers[kind].compress(data)
        result = (packed, kind) if not identity or len(packed) < len(data) else (data, None)
        record_compression(kind, len(data), len(result[0]), perf_counter() - started)
        return result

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
