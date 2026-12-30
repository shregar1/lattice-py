"""Define the supported values for encoding.

Import Encoding from constants.encoding.encoding.

Class:
    Encoding: Define the supported values for encoding.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.encoding.encoding import Encoding
    >>> hasattr(Encoding, "UTF_8")
    True
"""

from typing import Final

from constants.encoding.abstraction import IEncodingConstant


class Encoding(IEncodingConstant):
    """Define the supported values for encoding.

    Attributes:
        UTF_8 (Final[str]): Named value for utf 8.
        UTF_16 (Final[str]): Named value for utf 16.
        UTF_32 (Final[str]): Named value for utf 32.
        ASCII (Final[str]): Named value for ascii.
        LATIN_1 (Final[str]): Named value for latin 1.
        ISO_8859_1 (Final[str]): Named value for iso 8859 1.
        BASE64 (Final[str]): Named value for base64.
        HEX (Final[str]): Named value for hex.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.encoding.encoding import Encoding
        >>> hasattr(Encoding, "UTF_8")
        True
    """

    UTF_8: Final[str] = "utf-8"
    UTF_16: Final[str] = "utf-16"
    UTF_32: Final[str] = "utf-32"
    ASCII: Final[str] = "ascii"
    LATIN_1: Final[str] = "latin-1"
    ISO_8859_1: Final[str] = "iso-8859-1"
    BASE64: Final[str] = "base64"
    HEX: Final[str] = "hex"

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
        return "Encoding"
