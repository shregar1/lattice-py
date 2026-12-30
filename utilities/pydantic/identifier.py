"""Define identifier pydantic utilities types.

Import IdentifierField, URNField, ULIDField from utilities.pydantic.identifier.

Class:
    IdentifierField: Define identifier field behavior for IField.
    URNField: Define URN field behavior for IdentifierField.
    ULIDField: Define ULID field behavior for IdentifierField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.identifier import IdentifierField
    >>> hasattr(IdentifierField, "RULES")
    True
"""

from typing import Any, ClassVar
from uuid import UUID

from utilities.pydantic.abstraction import IField


class IdentifierField(IField):
    """Define identifier field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.identifier import IdentifierField
        >>> hasattr(IdentifierField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Identifier"}


# Works beside both str and UUID.
class URNField(IdentifierField):
    """Define URN field behavior for IdentifierField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        check_rule(value) (Any): Check rule.

    Example:
        >>> from utilities.pydantic.identifier import URNField
        >>> hasattr(URNField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Public identifier of the record",
        "examples": ["9491cac5-a6ba-595a-88fc-63233677e648"],
        "json_schema_extra": {"format": "uuid"},
    }

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            ValueError: Not a valid URN.
        """
        value = super().check_rule(value)
        try:
            UUID(str(value))
        except ValueError:
            raise ValueError("Not a valid URN") from None
        return value


class ULIDField(IdentifierField):
    """Define ULID field behavior for IdentifierField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.identifier import ULIDField
        >>> hasattr(ULIDField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Identifier that sorts by time",
        "examples": ["01ARZ3NDEKTSV4RRFFQ69G5FAV"],
        # Crockford Base32, which has no I, L, O or U.
        "pattern": r"^[0-7][0-9A-HJKMNP-TV-Z]{25}$",
    }
