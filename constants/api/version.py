"""Define the supported values for API version.

Import APIVersion from constants.api.version.

Class:
    APIVersion: Define the supported values for API version.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.version import APIVersion
    >>> hasattr(APIVersion, "V1")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIVersion(IAPIConstant):
    """Define the supported values for API version.

    Attributes:
        V1 (Final[str]): Named value for v1.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.version import APIVersion
        >>> hasattr(APIVersion, "V1")
        True
    """

    V1: Final[str] = "v1"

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
        return "APIVersion"
