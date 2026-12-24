from typing import Final, Self

from sqlalchemy.exc import DBAPIError

from constants.exception import ExceptionMessage
from exceptions.http.errors import ConflictException


# A row that cannot be deleted because rows in other tables point to it.
class StillInUseException(ConflictException):
    FOREIGN_KEY_VIOLATION: Final[str] = "23503"
    RESTRICT_VIOLATION: Final[str] = "23001"

    def __init__(self) -> None:
        super().__init__(ExceptionMessage.STILL_IN_USE)

    # The first code is also given for a row that points to nothing. Only the detail tells them apart.
    @classmethod
    def of_database(cls, error: DBAPIError) -> Self | None:
        code = getattr(error.orig, "sqlstate", None)
        detail = getattr(getattr(error.orig, "__cause__", None), "detail", None) or ""
        if code == cls.RESTRICT_VIOLATION:
            return cls()
        if code == cls.FOREIGN_KEY_VIOLATION and "still referenced" in detail:
            return cls()
        return None
