"""Define file field behavior for IField.

Import FileField from utilities.pydantic.file.

Class:
    FileField: Define file field behavior for IField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.file import FileField
    >>> hasattr(FileField, "RULES")
    True
"""

from typing import Any, ClassVar

from utilities.pydantic.abstraction import IField


class FileField(IField):
    """Define file field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.file import FileField
        >>> hasattr(FileField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Uploaded file"}
