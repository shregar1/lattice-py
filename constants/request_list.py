"""Define the supported values for request list.

Import RequestList from constants.request_list.

Class:
    RequestList: Define the supported values for request list.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.request_list import RequestList
    >>> hasattr(RequestList, "MAX_ITEMS")
    True
"""

from typing import Final

from constants.abstraction import IConstant


# How long a list in a request may be, unless its field names its own limit.
class RequestList(IConstant):
    """Define the supported values for request list.

    Attributes:
        MAX_ITEMS (Final[int]): Named value for max items.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.request_list import RequestList
        >>> hasattr(RequestList, "MAX_ITEMS")
        True
    """

    MAX_ITEMS: Final[int] = 100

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
        return "RequestList"
