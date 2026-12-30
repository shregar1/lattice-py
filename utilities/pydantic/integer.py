"""Define integer pydantic utilities types.

Import IntegerField, IDField, CountField from utilities.pydantic.integer.

Class:
    IntegerField: Define integer field behavior for IField.
    IDField: Define the shared D field contract.
    CountField: Define count field behavior for IntegerField.
    SequenceField: Define sequence field behavior for IntegerField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.integer import IntegerField
    >>> hasattr(IntegerField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class IntegerField(IField):
    # What a bigint column holds.
    """Define integer field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.integer import IntegerField
        >>> hasattr(IntegerField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"ge": -(2**63), "le": 2**63 - 1}


class IDField(IntegerField):
    """Define the shared D field contract.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.integer import IDField
        >>> hasattr(IDField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Internal identifier of the record",
        "examples": [1042],
        "ge": 1,
    }


class CountField(IntegerField):
    """Define count field behavior for IntegerField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.integer import CountField
        >>> hasattr(CountField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "How many there are", "examples": [12], "ge": 0}


class SequenceField(IntegerField):
    """Define sequence field behavior for IntegerField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.integer import SequenceField
        >>> hasattr(SequenceField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Position in the list", "examples": [1], "ge": 0}
