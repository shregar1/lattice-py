from typing import Any, ClassVar

from constants.request_list import RequestList
from utilities.pydantic.abstraction import IField


class ListField(IField):
    # Only for what a caller sends: output() has no limit.
    RULES: ClassVar[dict[str, Any]] = {
        "description": "List of items",
        "max_length": RequestList.MAX_ITEMS,
        "max_items": RequestList.MAX_ITEMS,
    }
    LENGTH_NAME = "Items"

    # A list that is too long is refused before its items are read.
    def check_text(self, value: Any) -> None:
        if isinstance(value, list):
            self.check_size(value)
        super().check_text(value)
