"""Define enum field behavior for IField.

Import EnumField from utilities.pydantic.enum.

Class:
    EnumField: Define enum field behavior for IField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.enum import EnumField
    >>> hasattr(EnumField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


# Takes an Enum, a constants class such as UserType, or a list of values.
class EnumField(IField):
    """Define enum field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.enum import EnumField
        >>> hasattr(EnumField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "One of a fixed set of values"}

    def __new__(cls, choices: Any, default: Any = ..., **options: Any) -> Any:
        """Allocate a new instance.

        Args:
            choices (Any): Choices.
            default (Any): Fallback when no explicit value is supplied.
            options (Any): Options controlling the operation.

        Returns:
            Any: New result for EnumField.

        Raises:
            None.
        """
        return super().__new__(
            cls, default, **{"examples": cls.values(choices)[:1], **options, "choices": choices}
        )
