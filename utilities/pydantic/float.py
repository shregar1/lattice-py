"""Define float field behavior for IField.

Import FloatField from utilities.pydantic.float.

Class:
    FloatField: Define float field behavior for IField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.float import FloatField
    >>> hasattr(FloatField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


# For a measurement or a score. An amount of money goes in a MoneyField.
class FloatField(IField):
    """Define float field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.float import FloatField
        >>> hasattr(FloatField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Number with decimals",
        "examples": [12.5],
        "allow_inf_nan": False,
    }
