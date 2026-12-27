import brotli

from constants.middleware.compression import Compression
from utilities.compression.abstraction import ICompressionUtility


class BrotliUtility(ICompressionUtility):
    QUALITY = Compression.QUALITY

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.QUALITY) -> bytes:
        return brotli.compress(data, quality=quality)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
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
        return "BrotliUtility"
