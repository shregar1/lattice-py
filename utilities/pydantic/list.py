"""Define list field behavior for IField.

Import ListField from utilities.pydantic.list.

Class:
    ListField: Define list field behavior for IField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.list import ListField
    >>> hasattr(ListField, "RULES")
    True
"""

from typing import Any, ClassVar

from constants.request_list import RequestList
from utilities.pydantic.abstraction import IField


class ListField(IField):
    # Only for what a caller sends: output() has no limit.
    """Define list field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        LENGTH_NAME (str): Named value for length name.

    Methods:
        check_text(value) (None): Check text.

    Example:
        >>> from utilities.pydantic.list import ListField
        >>> hasattr(ListField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "List of items",
        "max_length": RequestList.MAX_ITEMS,
        "max_items": RequestList.MAX_ITEMS,
    }
    LENGTH_NAME = "Items"

    # A list that is too long is refused before its items are read.
    def check_text(self, value: Any) -> None:
        """Check text.

        Args:
            value (Any): Value to process.

        Returns:
            None.

        Raises:
            None.
        """
        if isinstance(value, list):
            self.check_size(value)
        super().check_text(value)
