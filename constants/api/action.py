"""Define the supported values for API action.

Import APIAction from constants.api.action.

Class:
    APIAction: Define the supported values for API action.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.action import APIAction
    >>> hasattr(APIAction, "CREATE")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


class APIAction(IAPIConstant):
    # The part of a path that says what it does, after the version and the resource.
    """Define the supported values for API action.

    Attributes:
        CREATE (Final[str]): Named value for create.
        FETCH (Final[str]): Named value for fetch.
        LIST (Final[str]): Named value for list.
        UPDATE (Final[str]): Named value for update.
        PATCH (Final[str]): Named value for patch.
        DELETE (Final[str]): Named value for delete.
        FILTER (Final[str]): Named value for filter.
        SEARCH (Final[str]): Named value for search.
        DOWNLOAD (Final[str]): Named value for download.
        LOGIN (Final[str]): Named value for login.
        LOGOUT (Final[str]): Named value for logout.
        REGISTER (Final[str]): Named value for register.
        UPLOAD (Final[str]): Named value for upload.
        VERIFY (Final[str]): Named value for verify.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.action import APIAction
        >>> hasattr(APIAction, "CREATE")
        True
    """

    CREATE: Final[str] = "create"
    FETCH: Final[str] = "fetch"
    LIST: Final[str] = "list"
    UPDATE: Final[str] = "update"
    PATCH: Final[str] = "patch"
    DELETE: Final[str] = "delete"
    FILTER: Final[str] = "filter"
    SEARCH: Final[str] = "search"
    DOWNLOAD: Final[str] = "download"
    LOGIN: Final[str] = "login"
    LOGOUT: Final[str] = "logout"
    REGISTER: Final[str] = "register"
    UPLOAD: Final[str] = "upload"
    VERIFY: Final[str] = "verify"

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
        return "APIAction"
