"""Define the supported values for API tag.

Import APITag from constants.api.tag.

Class:
    APITag: Define the supported values for API tag.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.tag import APITag
    >>> hasattr(APITag, "DOCUMENT")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APITag(IAPIConstant):
    """Define the supported values for API tag.

    Attributes:
        DOCUMENT (Final[str]): Named value for document.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.tag import APITag
        >>> hasattr(APITag, "DOCUMENT")
        True
    """

    DOCUMENT: Final[str] = "DOCUMENT"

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
        return "APITag"
