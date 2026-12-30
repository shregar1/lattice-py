"""Define date pydantic utilities types.

Import IDateField, DateField from utilities.pydantic.date.

Class:
    IDateField: Define the shared date field contract.
    DateField: Define date field behavior for IDateField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.date import IDateField
    >>> hasattr(IDateField, "EARLIEST")
    True
"""

from datetime import UTC, date, datetime
from typing import Any, ClassVar

from pydantic_core import PydanticCustomError

from utilities.pydantic.abstraction import IField


# A day or a moment within the range that every part of the system can hold. A moment without a
# time zone counts as UTC.
class IDateField(IField):
    """Define the shared date field contract.

    Attributes:
        EARLIEST (ClassVar[datetime]): Named value for earliest.
        END (ClassVar[datetime]): Named value for end.

    Methods:
        check_size(value) (None): Check size.
        in_utc(value) (datetime): Return in utc for IDateField.

    Example:
        >>> from utilities.pydantic.date import IDateField
        >>> hasattr(IDateField, "EARLIEST")
        True
    """

    EARLIEST: ClassVar[datetime] = datetime(1900, 1, 1, tzinfo=UTC)
    END: ClassVar[datetime] = datetime(2200, 1, 1, tzinfo=UTC)

    def check_size(self, value: Any) -> None:
        """Check size.

        Args:
            value (Any): Value to process.

        Returns:
            None.

        Raises:
            PydanticCustomError: Date_out_of_range.
        """
        super().check_size(value)
        if isinstance(value, datetime):
            is_known = self.EARLIEST <= self.in_utc(value) < self.END
        elif isinstance(value, date):
            is_known = self.EARLIEST.date() <= value < self.END.date()
        else:
            return
        if not is_known:
            raise PydanticCustomError("date_out_of_range", "Date must be between the years 1900 and 2199")

    @staticmethod
    def in_utc(value: datetime) -> datetime:
        """Return in utc for IDateField.

        Args:
            value (datetime): Value to process.

        Returns:
            datetime: In utc result for IDateField.

        Raises:
            None.
        """
        return value if value.tzinfo else value.replace(tzinfo=UTC)


class DateField(IDateField):
    """Define date field behavior for IDateField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.date import DateField
        >>> hasattr(DateField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Date", "examples": ["2026-01-15"]}
