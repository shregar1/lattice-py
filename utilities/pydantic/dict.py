import json
from typing import Any, ClassVar

from constants.request_list import RequestList
from utilities.pydantic.abstraction import IField


class DictField(IField):
    RULES: ClassVar[dict[str, Any]] = {"description": "Values by name", "max_items": RequestList.MAX_ITEMS}
    LENGTH_NAME = "Properties"


# Can be stored in a JSON column as it is.
class JSONField(DictField):
    RULES: ClassVar[dict[str, Any]] = {"description": "JSON value"}

    def check_rule(self, value: Any) -> Any:
        value = super().check_rule(value)
        try:
            json.dumps(value, allow_nan=False)
        except (TypeError, ValueError, RecursionError):
            raise ValueError("Not a JSON value") from None
        return value
