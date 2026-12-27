from abc import abstractmethod
from typing import ClassVar

from constants.middleware.compression import Compression
from exceptions.http import BadInputException, PayloadTooLargeException
from utilities.abstraction import IUtility
from utilities.blocking_io import run_blocking


# Large data is handled on another thread, so that other requests go on meanwhile.
class ICompressionUtility(IUtility):
    QUALITY: ClassVar[int]

    @classmethod
    async def compress(cls, data: bytes, quality: int | None = None) -> bytes:
        quality = cls.QUALITY if quality is None else quality
        if len(data) < Compression.BACKGROUND_BYTES:
            return cls.compress_now(data, quality)
        return await run_blocking(cls.compress_now, data, quality)

    # A few bytes can unpack to gigabytes, so nothing larger than the limit is ever unpacked.
    @classmethod
    async def decompress(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
        return await run_blocking(cls.decompress_now, data, limit)

    @staticmethod
    @abstractmethod
    def compress_now(data: bytes, quality: int) -> bytes: ...

    @classmethod
    @abstractmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes: ...

    @staticmethod
    def broken() -> BadInputException:
        return BadInputException("The compressed data is damaged or incomplete")

    @staticmethod
    def too_large(limit: int) -> PayloadTooLargeException:
        return PayloadTooLargeException(f"The data unpacks to more than {limit} bytes")

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
