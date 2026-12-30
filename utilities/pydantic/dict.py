"""Define dict pydantic utilities types.

Import DictField, JSONField from utilities.pydantic.dict.

Class:
    DictField: Define dict field behavior for IField.
    JSONField: Define JSON field behavior for DictField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.dict import DictField
    >>> hasattr(DictField, "RULES")
    True
"""

import json
from typing import Any, ClassVar

from constants.request_list import RequestList
from utilities.pydantic.abstraction import IField


class DictField(IField):
    """Define dict field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        LENGTH_NAME (str): Named value for length name.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.dict import DictField
        >>> hasattr(DictField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Values by name", "max_items": RequestList.MAX_ITEMS}
    LENGTH_NAME = "Properties"


# Can be stored in a JSON column as it is.
class JSONField(DictField):
    """Define JSON field behavior for DictField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        check_rule(value) (Any): Check rule.

    Example:
        >>> from utilities.pydantic.dict import JSONField
        >>> hasattr(JSONField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "JSON value"}

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            ValueError: Not a JSON value.
        """
        value = super().check_rule(value)
        try:
            json.dumps(value, allow_nan=False)
        except (TypeError, ValueError, RecursionError):
            raise ValueError("Not a JSON value") from None
        return value
