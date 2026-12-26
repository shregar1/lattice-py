from typing import Any, ClassVar

from pydantic import WithJsonSchema
from pydantic.fields import FieldInfo
from pydantic_core import PydanticCustomError

from utilities.pydantic.abstraction import IField


# Takes 0 and 1 as well, also beside StrictBool.
class BooleanField(IField):
    RULES: ClassVar[dict[str, Any]] = {"examples": [True]}

    def validate(self, value: Any, check_type: Any) -> Any:
        return super().validate(self.read(value), check_type)

    def read(self, value: Any) -> Any:
        return bool(value) if type(value) is int and value in (0, 1) else value


# For a form, where every value arrives as text. The DTO still gets a real boolean. A form sends blank
# text for what was not filled in, so that is null.
class StringBooleanField(BooleanField):
    RULES: ClassVar[dict[str, Any]] = {"examples": ["true"]}
    TEXTS: ClassVar[dict[str, bool]] = {
        "true": True,
        "1": True,
        "yes": True,
        "on": True,
        "false": False,
        "0": False,
        "no": False,
        "off": False,
    }

    def read(self, value: Any) -> Any:
        if not isinstance(value, str):
            return super().read(value)
        if not value.strip():
            return None
        found = self.TEXTS.get(value.strip().lower())
        if found is None:
            raise PydanticCustomError("not_a_boolean", "Must be true or false")
        return found

    # The docs show the text that a form sends.
    def field(self, default: Any) -> FieldInfo:
        field = super().field(default)
        shown = WithJsonSchema({"type": "string", "enum": ["true", "false"]}, mode="validation")
        field.metadata = [*field.metadata, shown]
        return field
