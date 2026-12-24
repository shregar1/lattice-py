import brotli

from constants.middleware.compression import Compression
from utilities.blocking_io import run_blocking
from utilities.compression.abstraction import ICompressionUtility


class BrotliUtility(ICompressionUtility):
    @classmethod
    async def compress(cls, data: bytes, quality: int = Compression.QUALITY) -> bytes:
        if len(data) < Compression.BACKGROUND_BYTES:
            return cls.compress_now(data, quality)
        return await run_blocking(cls.compress_now, data, quality)

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.QUALITY) -> bytes:
        return brotli.compress(data, quality=quality)

    @property
    def entity(self) -> str:
        return "BrotliUtility"
