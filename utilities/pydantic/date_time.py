from datetime import datetime
from typing import Any

from utilities.pydantic.date import IDateField


class DateTimeField(IDateField):
    RULES = {"description": "Date and time", "examples": ["2026-01-15T09:00:00Z"]}

    def check_rule(self, value: Any) -> Any:
        return self.in_utc(value) if isinstance(value, datetime) else value


class CreatedAtField(DateTimeField):
    RULES = {"description": "When the record was created"}


class ExpiresAtField(DateTimeField):
    RULES = {"description": "When it stops being valid"}
