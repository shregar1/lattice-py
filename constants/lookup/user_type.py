"""Define the supported values for user type.

Import UserType from constants.lookup.user_type.

Class:
    UserType: Define the supported values for user type.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.lookup.user_type import UserType
    >>> hasattr(UserType, "ADMIN")
    True
"""

from typing import Final

from constants.lookup.abstraction import ILookupConstant


class UserType(ILookupConstant):
    """Define the supported values for user type.

    Attributes:
        ADMIN (Final[str]): Named value for admin.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.lookup.user_type import UserType
        >>> hasattr(UserType, "ADMIN")
        True
    """

    ADMIN: Final[str] = "ADMIN"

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
        return "UserType"
