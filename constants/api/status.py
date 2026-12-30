"""Define the supported values for API status.

Import APIStatus from constants.api.status.

Class:
    APIStatus: Define the supported values for API status.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.status import APIStatus
    >>> hasattr(APIStatus, "SUCCESS")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIStatus(IAPIConstant):
    """Define the supported values for API status.

    Attributes:
        SUCCESS (Final[str]): Named value for success.
        FAILED (Final[str]): Named value for failed.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.status import APIStatus
        >>> hasattr(APIStatus, "SUCCESS")
        True
    """

    SUCCESS: Final[str] = "SUCCESS"
    FAILED: Final[str] = "FAILED"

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
        return "APIStatus"
