"""Define the supported values for content encoding.

Import ContentEncoding from constants.encoding.content_encoding.

Class:
    ContentEncoding: Define the supported values for content encoding.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.encoding.content_encoding import ContentEncoding
    >>> hasattr(ContentEncoding, "GZIP")
    True
"""

from typing import Final

from constants.encoding.abstraction import IEncodingConstant


class ContentEncoding(IEncodingConstant):
    """Define the supported values for content encoding.

    Attributes:
        ZSTD (Final[str]): Zstandard content coding.
        GZIP (Final[str]): Named value for gzip.
        DEFLATE (Final[str]): Named value for deflate.
        BR (Final[str]): Named value for br.
        IDENTITY (Final[str]): Named value for identity.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.encoding.content_encoding import ContentEncoding
        >>> hasattr(ContentEncoding, "GZIP")
        True
    """

    ZSTD: Final[str] = "zstd"
    GZIP: Final[str] = "gzip"
    DEFLATE: Final[str] = "deflate"
    BR: Final[str] = "br"
    IDENTITY: Final[str] = "identity"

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
        return "ContentEncoding"
