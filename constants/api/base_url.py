"""Define the supported values for API base URL.

Import APIBaseURL from constants.api.base_url.

Class:
    APIBaseURL: Define the supported values for API base URL.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.base_url import APIBaseURL
    >>> hasattr(APIBaseURL, "API")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIBaseURL(IAPIConstant):
    """Define the supported values for API base URL.

    Attributes:
        API (Final[str]): Named value for api.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.base_url import APIBaseURL
        >>> hasattr(APIBaseURL, "API")
        True
    """

    API: Final[str] = "/api"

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
        return "APIBaseURL"
