"""Provide reusable content disposition operations.

Import ContentDispositionUtility from utilities.request.disposition.

Class:
    ContentDispositionUtility: Provide reusable content disposition operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.request.disposition import ContentDispositionUtility
    >>> hasattr(ContentDispositionUtility, "SAFE_ASCII")
    True
"""

import re
import unicodedata
from urllib.parse import quote

from utilities.request.abstraction import IRequestUtility


class ContentDispositionUtility(IRequestUtility):
    """Provide reusable content disposition operations.

    Attributes:
        SAFE_ASCII (Any): Named value for safe ascii.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(disposition, filename, fallback='download') (str): Build content disposition utility.

    Example:
        >>> from utilities.request.disposition import ContentDispositionUtility
        >>> hasattr(ContentDispositionUtility, "SAFE_ASCII")
        True
    """

    SAFE_ASCII = re.compile(r"[^A-Za-z0-9._ -]+")

    # RFC 6266 / RFC 5987: an ASCII filename for old clients and filename* with the exact UTF-8 name.
    @classmethod
    def build(
        cls,
        disposition: str,
        filename: str | None,
        fallback: str = "download",
    ) -> str:
        """Build content disposition utility.

        Args:
            disposition (str): Disposition.
            filename (str | None): Name of the file being processed.
            fallback (str): Fallback.

        Returns:
            str: Build result for ContentDispositionUtility.

        Raises:
            None.
        """
        name = "".join(
            character
            for character in str(filename or "")
            if not unicodedata.category(character).startswith("C")
        ).strip()
        if not name:
            return f'{disposition}; filename="{fallback}"'
        letters = "".join(
            character
            for character in unicodedata.normalize("NFKD", name)
            if not unicodedata.combining(character)
        )
        ascii_name = cls.SAFE_ASCII.sub("_", letters).strip(" ")
        if not ascii_name.strip("._ "):
            ascii_name = fallback
        if ascii_name == name:
            return f'{disposition}; filename="{ascii_name}"'
        return f"{disposition}; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(name, safe='')}"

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
        return "ContentDispositionUtility"
