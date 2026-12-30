"""Define the supported values for page.

Import Page from constants.page.

Class:
    Page: Define the supported values for page.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.page import Page
    >>> hasattr(Page, "DEFAULT_LIMIT")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Page(IConstant):
    """Define the supported values for page.

    Attributes:
        DEFAULT_LIMIT (Final[int]): Named value for default limit.
        MAX_LIMIT (Final[int]): Named value for max limit.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.page import Page
        >>> hasattr(Page, "DEFAULT_LIMIT")
        True
    """

    DEFAULT_LIMIT: Final[int] = 20
    MAX_LIMIT: Final[int] = 100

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
        return "Page"
