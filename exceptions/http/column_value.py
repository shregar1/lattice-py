"""Report a column value failure.

Import ColumnValueException from exceptions.http.column_value.

Class:
    ColumnValueException: Report a column value failure.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.http.column_value import ColumnValueException
    >>> hasattr(ColumnValueException, "REASONS")
    True
"""

from typing import ClassVar, Self

from sqlalchemy.exc import DBAPIError, DontWrapMixin

from exceptions.http.errors import BadInputException


# A value that its column cannot hold. SQLAlchemy would hide it in an error of its own without the
# mixin.
class ColumnValueException(BadInputException, DontWrapMixin):
    # The codes PostgreSQL gives when it refuses a value. Any other error of it is ours.
    """Report a column value failure.

    Attributes:
        REASONS (ClassVar[dict[str, str]]): Named value for reasons.
        LIMITS (ClassVar[dict[str, str]]): Named value for limits.
        field (str | None): Field.

    Methods:
        of_database(error) (Self | None): Translate a recognized database value error into a field-specific exception.

    Example:
        >>> from exceptions.http.column_value import ColumnValueException
        >>> hasattr(ColumnValueException, "REASONS")
        True
    """

    REASONS: ClassVar[dict[str, str]] = {
        # asyncpg gives this one itself, before it sends the value.
        "22000": "Value does not fit its type",
        "22001": "Text is too long",
        "22003": "Number is out of range",
        "22007": "Value is not a date",
        "22008": "Date does not exist",
        "22021": "Text has a character that is not allowed",
        "22P02": "Value is not of the right type",
        "22P05": "Text has a character that is not allowed",
        "23514": "Value is not allowed",
    }
    # How the rules that a model gives its table end: order_total_range.
    LIMITS: ClassVar[dict[str, str]] = {
        "_length": "Text is too long",
        "_range": "Number is out of range",
    }

    def __init__(self, field: str | None, reason: str) -> None:
        """Initialize ColumnValueException with field, reason.

        Args:
            field (str | None): Field.
            reason (str): Reason.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(f"{field}: {reason}" if field else reason)
        self.field = field

    # SQL written by hand has no types that check, so the database is the first to refuse.
    @classmethod
    def of_database(cls, error: DBAPIError) -> Self | None:
        """Translate a recognized database value error into a field-specific exception.

        Args:
            error (DBAPIError): Failure to report or translate.

        Returns:
            Self | None: Of database result for ColumnValueException.

        Raises:
            None.
        """
        reason = cls.REASONS.get(getattr(error.orig, "sqlstate", None) or "")
        if reason is None:
            return None
        # SQLAlchemy wraps the error of asyncpg, which knows the table and the rule.
        cause = getattr(error.orig, "__cause__", None)
        table, rule = getattr(cause, "table_name", None), getattr(cause, "constraint_name", None)
        for ending, limit in cls.LIMITS.items():
            if table and rule and rule.startswith(f"{table}_") and rule.endswith(ending):
                return cls(field=rule.removeprefix(f"{table}_").removesuffix(ending), reason=limit)
        return cls(field=None, reason=reason)
