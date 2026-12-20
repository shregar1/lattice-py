from datetime import UTC, datetime
from typing import ClassVar, Self

from pydantic import model_validator

from dtos.abstraction import IDTO


class IRequestDTO(IDTO):
    # Pairs of fields where the second may not be below the first, such as a start and an end.
    ORDER: ClassVar[tuple[tuple[str, str], ...]] = ()

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        for first, last in self.ORDER:
            low, high = getattr(self, first), getattr(self, last)
            if low is None or high is None:
                continue
            if isinstance(low, datetime):
                low, high = self._with_timezone(low), self._with_timezone(high)
            if high < low:
                raise ValueError(f"{last} cannot be below {first}")
        return self

    # One of the two may come without a time zone, and then Python refuses to compare them.
    @staticmethod
    def _with_timezone(value: datetime) -> datetime:
        return value if value.tzinfo else value.replace(tzinfo=UTC)
