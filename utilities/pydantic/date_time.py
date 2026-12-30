"""Define date time pydantic utilities types.

Import DateTimeField, CreatedAtField, ExpiresAtField from utilities.pydantic.date_time.

Class:
    DateTimeField: Define date time field behavior for IDateField.
    CreatedAtField: Define created at field behavior for DateTimeField.
    ExpiresAtField: Define expires at field behavior for DateTimeField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.date_time import DateTimeField
    >>> hasattr(DateTimeField, "RULES")
    True
"""

from datetime import datetime
from typing import Any, ClassVar

from utilities.pydantic.date import IDateField


class DateTimeField(IDateField):
    """Define date time field behavior for IDateField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        check_rule(value) (Any): Check rule.

    Example:
        >>> from utilities.pydantic.date_time import DateTimeField
        >>> hasattr(DateTimeField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Date and time", "examples": ["2026-01-15T09:00:00Z"]}

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Check rule result for DateTimeField.

        Raises:
            None.
        """
        return self.in_utc(value) if isinstance(value, datetime) else value


class CreatedAtField(DateTimeField):
    """Define created at field behavior for DateTimeField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.date_time import CreatedAtField
        >>> hasattr(CreatedAtField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "When the record was created"}


class ExpiresAtField(DateTimeField):
    """Define expires at field behavior for DateTimeField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.date_time import ExpiresAtField
        >>> hasattr(ExpiresAtField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "When it stops being valid"}
