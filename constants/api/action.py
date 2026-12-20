from typing import Final

from constants.api.abstraction import IAPIConstant


class APIAction(IAPIConstant):
    # The part of a path that says what it does, after the version and the resource.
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
        return "APIAction"
