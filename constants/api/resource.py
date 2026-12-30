"""Define the supported values for API resource.

Import APIResource from constants.api.resource.

Class:
    APIResource: Define the supported values for API resource.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.resource import APIResource
    >>> hasattr(APIResource, "DOCUMENT")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIResource(IAPIConstant):
    # What the API is about: the first part of a path, or the one after the user.
    """Define the supported values for API resource.

    Attributes:
        DOCUMENT (Final[str]): Named value for document.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.resource import APIResource
        >>> hasattr(APIResource, "DOCUMENT")
        True
    """

    DOCUMENT: Final[str] = "document"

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
        return "APIResource"
