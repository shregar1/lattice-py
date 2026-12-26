from typing import Any, ClassVar
from uuid import UUID

from utilities.pydantic.abstraction import IField


class IdentifierField(IField):
    RULES: ClassVar[dict[str, Any]] = {"description": "Identifier"}


# Works beside both str and UUID.
class URNField(IdentifierField):
    RULES: ClassVar[dict[str, Any]] = {
        "description": "Public identifier of the record",
        "examples": ["9491cac5-a6ba-595a-88fc-63233677e648"],
        "json_schema_extra": {"format": "uuid"},
    }

    def check_rule(self, value: Any) -> Any:
        value = super().check_rule(value)
        try:
            UUID(str(value))
        except ValueError:
            raise ValueError("Not a valid URN") from None
        return value


class ULIDField(IdentifierField):
    RULES: ClassVar[dict[str, Any]] = {
        "description": "Identifier that sorts by time",
        "examples": ["01ARZ3NDEKTSV4RRFFQ69G5FAV"],
        # Crockford Base32, which has no I, L, O or U.
        "pattern": r"^[0-7][0-9A-HJKMNP-TV-Z]{25}$",
    }
