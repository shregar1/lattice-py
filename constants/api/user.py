"""Define the supported values for API user.

Import APIUser from constants.api.user.

Class:
    APIUser: Define the supported values for API user.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.user import APIUser
    >>> hasattr(APIUser, "ADMIN")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIUser(IAPIConstant):
    # The part of a path that says whose API it is, before the resource.
    """Define the supported values for API user.

    Attributes:
        ADMIN (Final[str]): Named value for admin.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.user import APIUser
        >>> hasattr(APIUser, "ADMIN")
        True
    """

    ADMIN: Final[str] = "admin"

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
        return "APIUser"
