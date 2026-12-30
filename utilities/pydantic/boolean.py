"""Define boolean pydantic utilities types.

Import BooleanField, StringBooleanField from utilities.pydantic.boolean.

Class:
    BooleanField: Define boolean field behavior for IField.
    StringBooleanField: Define string boolean field behavior for BooleanField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.boolean import BooleanField
    >>> hasattr(BooleanField, "RULES")
    True
"""

from typing import Any, ClassVar

from pydantic import WithJsonSchema
from pydantic.fields import FieldInfo
from pydantic_core import PydanticCustomError

from utilities.pydantic.abstraction import IField


# Takes 0 and 1 as well, also beside StrictBool.
class BooleanField(IField):
    """Define boolean field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        validate(value, check_type) (Any): Validate boolean field.
        read(value) (Any): Read boolean field.

    Example:
        >>> from utilities.pydantic.boolean import BooleanField
        >>> hasattr(BooleanField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"examples": [True]}

    def validate(self, value: Any, check_type: Any) -> Any:
        """Validate boolean field.

        Args:
            value (Any): Value to process.
            check_type (Any): Check type.

        Returns:
            Any: Validate result for BooleanField.

        Raises:
            None.
        """
        return super().validate(self.read(value), check_type)

    def read(self, value: Any) -> Any:
        """Read boolean field.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Read result for BooleanField.

        Raises:
            None.
        """
        return bool(value) if type(value) is int and value in (0, 1) else value


# For a form, where every value arrives as text. The DTO still gets a real boolean. A form sends blank
# text for what was not filled in, so that is null.
class StringBooleanField(BooleanField):
    """Define string boolean field behavior for BooleanField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        TEXTS (ClassVar[dict[str, bool]]): Named value for texts.

    Methods:
        read(value) (Any): Read string boolean field.
        field(default) (FieldInfo): Return field for StringBooleanField.

    Example:
        >>> from utilities.pydantic.boolean import StringBooleanField
        >>> hasattr(StringBooleanField, "RULES")
        True
    """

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
        """Read string boolean field.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Read result for StringBooleanField.

        Raises:
            PydanticCustomError: Not_a_boolean.
        """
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
        """Return field for StringBooleanField.

        Args:
            default (Any): Fallback when no explicit value is supplied.

        Returns:
            FieldInfo: Field returned to the caller.

        Raises:
            None.
        """
        field = super().field(default)
        shown = WithJsonSchema({"type": "string", "enum": ["true", "false"]}, mode="validation")
        field.metadata = [*field.metadata, shown]
        return field
