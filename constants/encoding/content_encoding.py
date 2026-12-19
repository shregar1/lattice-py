from typing import Final

from constants.encoding.abstraction import IEncodingConstant


class ContentEncoding(IEncodingConstant):
    GZIP: Final[str] = "gzip"
    DEFLATE: Final[str] = "deflate"
    BR: Final[str] = "br"
    IDENTITY: Final[str] = "identity"

    @property
    def entity(self) -> str:
        return "ContentEncoding"
