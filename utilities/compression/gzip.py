import gzip
import zlib

from constants.middleware.compression import Compression
from utilities.compression.abstraction import ICompressionUtility


class GzipUtility(ICompressionUtility):
    QUALITY = Compression.GZIP_LEVEL

    @staticmethod
    def compress_now(data: bytes, quality: int = Compression.GZIP_LEVEL) -> bytes:
        # Without a time in it, the same data always gives the same bytes.
        return gzip.compress(data, compresslevel=quality, mtime=0)

    @classmethod
    def decompress_now(cls, data: bytes, limit: int = Compression.MAXIMUM_BYTES) -> bytes:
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
        return "GzipUtility"
