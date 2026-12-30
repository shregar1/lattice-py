"""Define decimal pydantic utilities types.

Import DecimalField, MoneyField, PercentageField from utilities.pydantic.decimal.

Class:
    DecimalField: Define decimal field behavior for IField.
    MoneyField: Define money field behavior for DecimalField.
    PercentageField: Define percentage field behavior for DecimalField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.decimal import DecimalField
    >>> hasattr(DecimalField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class DecimalField(IField):
    """Define decimal field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.decimal import DecimalField
        >>> hasattr(DecimalField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"allow_inf_nan": False}


# Pass ge=None where an amount can be negative, such as a refund.
class MoneyField(DecimalField):
    # Above this a float no longer keeps the cents.
    """Define money field behavior for DecimalField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.decimal import MoneyField
        >>> hasattr(MoneyField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Amount of money",
        "examples": [2500.5],
        "ge": 0,
        "le": 10**13,
    }


class PercentageField(DecimalField):
    """Define percentage field behavior for DecimalField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.decimal import PercentageField
        >>> hasattr(PercentageField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Percentage from 0 to 100",
        "examples": [12.5],
        "ge": 0,
        "le": 100,
    }
