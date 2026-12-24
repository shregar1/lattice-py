from datetime import date, datetime, timezone
from typing import Any, ClassVar

from pydantic_core import PydanticCustomError

from utilities.pydantic.abstraction import IField


# A day or a moment within the range that every part of the system can hold. A moment without a
# time zone counts as UTC.
class IDateField(IField):
    EARLIEST: ClassVar[datetime] = datetime(1900, 1, 1, tzinfo=timezone.utc)
    END: ClassVar[datetime] = datetime(2200, 1, 1, tzinfo=timezone.utc)

    def check_size(self, value: Any) -> None:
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
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


class DateField(IDateField):
    RULES = {"description": "Date", "examples": ["2026-01-15"]}
