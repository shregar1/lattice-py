"""Define the common interface for utilities.compression.

Extend ICompressionUtility when adding implementations to utilities.compression.

Class:
    ICompressionUtility: Define the shared compression utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.compression.abstraction import ICompressionUtility
    >>> "QUALITY" in ICompressionUtility.__annotations__
    True
"""

from abc import abstractmethod
from typing import ClassVar

from constants.middleware.compression import Compression
from exceptions.app import BadInputException, PayloadTooLargeException
from utilities.abstraction import IUtility
from utilities.blocking_io import run_blocking


# Large data is handled on another thread, so that other requests go on meanwhile.
class ICompressionUtility(IUtility):
    """Define the shared compression utility contract.

    Attributes:
        QUALITY (ClassVar[int]): Default compression quality used when no override is supplied.
        entity (str): Name used to identify the component within its layer.

    Methods:
        compress(data, quality=None) (bytes): Compress the supplied bytes using the selected quality setting.
        decompress(data, limit=...) (bytes): Expand the compressed bytes subject to the output limit.
        compress_now(data, quality) (bytes): Compress the payload synchronously with the requested quality.
        decompress_now(data, limit=...) (bytes): Expand the payload synchronously and enforce the configured size limit.
        broken() (BadInputException): Return broken for ICompressionUtility.
        too_large(limit) (PayloadTooLargeException): Return too large for ICompressionUtility.

    Example:
        >>> from utilities.compression.abstraction import ICompressionUtility
        >>> "QUALITY" in ICompressionUtility.__annotations__
        True
    """

    QUALITY: ClassVar[int]

    @classmethod
    async def compress(cls, data: bytes, quality: int | None = None) -> bytes:
        """Compress the supplied bytes using the selected quality setting.

        Args:
            data (bytes): Input data for this operation.
            quality (int | None): Quality.

        Returns:
            bytes: Compress result for ICompressionUtility.

        Raises:
            None.
        """
        quality = cls.QUALITY if quality is None else quality
        if len(data) < Compression.BACKGROUND_BYTES:
            return cls.compress_now(data, quality)
        return await run_blocking(cls.compress_now, data, quality)

    # A few bytes can unpack to gigabytes, so nothing larger than the limit is ever unpacked.
    @classmethod
    async def decompress(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Expand the compressed bytes subject to the output limit.

        Args:
            data (bytes): Input data for this operation.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Decompress result for ICompressionUtility.

        Raises:
            None.
        """
        return await run_blocking(cls.decompress_now, data, limit)

    @staticmethod
    @abstractmethod
    def compress_now(data: bytes, quality: int) -> bytes:
        """Compress the payload synchronously with the requested quality.

        Args:
            data (bytes): Input data for this operation.
            quality (int): Quality.

        Returns:
            bytes: Compress now result for ICompressionUtility.

        Raises:
            None.
        """
        ...

    @classmethod
    @abstractmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        """Expand the payload synchronously and enforce the configured size limit.

        Args:
            data (bytes): Input data for this operation.
            limit (int): Upper bound enforced by the operation.

        Returns:
            bytes: Decompress now result for ICompressionUtility.

        Raises:
            None.
        """
        ...

    @staticmethod
    def broken() -> BadInputException:
        """Return broken for ICompressionUtility.

        Args:
            None.

        Returns:
            BadInputException: Broken result for ICompressionUtility.

        Raises:
            None.
        """
        return BadInputException("The compressed data is damaged or incomplete")

    @staticmethod
    def too_large(limit: int) -> PayloadTooLargeException:
        """Return too large for ICompressionUtility.

        Args:
            limit (int): Upper bound enforced by the operation.

        Returns:
            PayloadTooLargeException: Too large result for ICompressionUtility.

        Raises:
            None.
        """
        return PayloadTooLargeException(f"The data unpacks to more than {limit} bytes")

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
