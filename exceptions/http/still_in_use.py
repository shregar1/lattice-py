"""Report a still in use failure.

Import StillInUseException from exceptions.http.still_in_use.

Class:
    StillInUseException: Report a still in use failure.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.http.still_in_use import StillInUseException
    >>> hasattr(StillInUseException, "FOREIGN_KEY_VIOLATION")
    True
"""

from typing import Final, Self

from sqlalchemy.exc import DBAPIError

from constants.exception import ExceptionMessage
from exceptions.http.errors import ConflictException


# A row that cannot be deleted because rows in other tables point to it.
class StillInUseException(ConflictException):
    """Report a still in use failure.

    Attributes:
        FOREIGN_KEY_VIOLATION (Final[str]): Named value for foreign key violation.
        RESTRICT_VIOLATION (Final[str]): Named value for restrict violation.

    Methods:
        of_database(error) (Self | None): Recognize a database reference conflict that prevents removal.

    Example:
        >>> from exceptions.http.still_in_use import StillInUseException
        >>> hasattr(StillInUseException, "FOREIGN_KEY_VIOLATION")
        True
    """

    FOREIGN_KEY_VIOLATION: Final[str] = "23503"
    RESTRICT_VIOLATION: Final[str] = "23001"

    def __init__(self) -> None:
        """Initialize StillInUseException.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(ExceptionMessage.STILL_IN_USE)

    # The first code is also given for a row that points to nothing. Only the detail tells them apart.
    @classmethod
    def of_database(cls, error: DBAPIError) -> Self | None:
        """Recognize a database reference conflict that prevents removal.

        Args:
            error (DBAPIError): Failure to report or translate.

        Returns:
            Self | None: Of database result for StillInUseException.

        Raises:
            None.
        """
        code = getattr(error.orig, "sqlstate", None)
        detail = getattr(getattr(error.orig, "__cause__", None), "detail", None) or ""
        if code == cls.RESTRICT_VIOLATION:
            return cls()
        if code == cls.FOREIGN_KEY_VIOLATION and "still referenced" in detail:
            return cls()
        return None
