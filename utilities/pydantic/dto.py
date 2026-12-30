"""Define DTO field behavior for IField.

Import DTOField from utilities.pydantic.dto.

Class:
    DTOField: Define DTO field behavior for IField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.dto import DTOField
    >>> hasattr(DTOField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class DTOField(IField):
    """Define DTO field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.dto import DTOField
        >>> hasattr(DTOField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Nested object"}
