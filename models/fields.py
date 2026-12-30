"""Define fields models types.

Import IModelField, IntegerField, SmallIntegerField from models.fields.

Class:
    IModelField: Define the shared model field contract.
    IntegerField: Represent the stored fields of a integer field record.
    SmallIntegerField: Represent the stored fields of a small integer field record.
    ForeignKeyField: Represent the stored fields of a foreign key field record.
    FloatField: Represent the stored fields of a float field record.
    DecimalField: Represent the stored fields of a decimal field record.
    MoneyField: Represent the stored fields of a money field record.
    BooleanField: Represent the stored fields of a boolean field record.
    DateField: Represent the stored fields of a date field record.
    DateTimeField: Represent the stored fields of a date time field record.
    StringField: Represent the stored fields of a string field record.
    TextField: Represent the stored fields of a text field record.
    EmailField: Represent the stored fields of a email field record.
    URLField: Represent the stored fields of a URL field record.
    UUIDField: Represent the stored fields of a UUID field record.
    JSONField: Represent the stored fields of a JSON field record.
    SecretField: Represent the stored fields of a secret field record.
    BinaryField: Represent the stored fields of a binary field record.

Method:
    None.

Var:
    None.

Example:
    >>> from models.fields import BinaryField
    >>> BinaryField is not None
    True
"""

from typing import Any, ClassVar

from sqlalchemy import BigInteger, LargeBinary, Numeric, REAL, SmallInteger, Text
from sqlalchemy.types import TypeEngine

from abstractions.column import ColumnOptions
from constants.db.limit import DBLimit
from utilities import pydantic as fields


# The fields of a model, one for each kind of column. A field says what the column is and what it
# holds, once: pydantic checks it when the model is made, and the column checks it again when it is
# written. Only what the column itself limits belongs here. The rules of a form go on its DTO.
class IModelField(fields.IField):
    # The type of the column, when the annotation does not say it.
    """Define the shared model field contract.

    Attributes:
        COLUMN (ClassVar[TypeEngine[Any] | None]): Named value for column.
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import IModelField
        >>> hasattr(IModelField, "COLUMN")
        True
    """

    COLUMN: ClassVar[TypeEngine[Any] | None] = None
    LIMITS: ClassVar[dict[str, Any]] = {}

    def __new__(cls, default: Any = ..., *, unique: bool = False, **options: Any) -> Any:
        """Allocate a new instance.

        Args:
            default (Any): Fallback when no explicit value is supplied.
            unique (bool): Unique.
            options (Any): Options controlling the operation.

        Returns:
            Any: Field returned to the caller.

        Raises:
            None.
        """
        field = cls.output(default, **{**cls.LIMITS, **options})
        if cls.COLUMN is not None:
            field.metadata = [*field.metadata, cls.COLUMN]
        if unique:
            field.metadata.append(ColumnOptions(unique=True))
        return field


class IntegerField(IModelField, fields.IntegerField):
    """Represent the stored fields of a integer field record.

    Attributes:
        COLUMN (BigInteger): Named value for column.

    Methods:
        None.

    Example:
        >>> from models.fields import IntegerField
        >>> hasattr(IntegerField, "COLUMN")
        True
    """

    COLUMN = BigInteger()


class SmallIntegerField(IModelField, fields.IntegerField):
    """Represent the stored fields of a small integer field record.

    Attributes:
        COLUMN (SmallInteger): Named value for column.

    Methods:
        None.

    Example:
        >>> from models.fields import SmallIntegerField
        >>> hasattr(SmallIntegerField, "COLUMN")
        True
    """

    COLUMN = SmallInteger()


class ForeignKeyField(IntegerField, fields.IDField):
    """Represent the stored fields of a foreign key field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import ForeignKeyField
        >>> ForeignKeyField.__name__
        'ForeignKeyField'
    """

    def __new__(cls, default: Any = ..., *, references: str, unique: bool = False, **options: Any) -> Any:
        """Allocate a new instance.

        Args:
            default (Any): Fallback when no explicit value is supplied.
            references (str): References.
            unique (bool): Unique.
            options (Any): Options controlling the operation.

        Returns:
            Any: Field returned to the caller.

        Raises:
            ValueError: Use a qualified foreign key target such as public.user.id.
        """
        if not references.strip() or "." not in references:
            raise ValueError("Use a qualified foreign key target such as public.user.id")
        field = super().__new__(cls, default, **options)
        field.metadata.append(ColumnOptions(references=references, unique=unique))
        return field


class FloatField(IModelField, fields.FloatField):
    """Represent the stored fields of a float field record.

    Attributes:
        COLUMN (REAL): Named value for column.

    Methods:
        None.

    Example:
        >>> from models.fields import FloatField
        >>> hasattr(FloatField, "COLUMN")
        True
    """

    COLUMN = REAL()


class DecimalField(IModelField, fields.DecimalField):
    """Represent the stored fields of a decimal field record.

    Attributes:
        COLUMN (Numeric): Named value for column.

    Methods:
        None.

    Example:
        >>> from models.fields import DecimalField
        >>> hasattr(DecimalField, "COLUMN")
        True
    """

    COLUMN = Numeric()


class MoneyField(DecimalField):
    """Represent the stored fields of a money field record.

    Attributes:
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import MoneyField
        >>> hasattr(MoneyField, "LIMITS")
        True
    """

    LIMITS: ClassVar[dict[str, Any]] = {"ge": 0, "le": DBLimit.MONEY}


class BooleanField(IModelField, fields.BooleanField):
    """Represent the stored fields of a boolean field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import BooleanField
        >>> BooleanField.__name__
        'BooleanField'
    """


class DateField(IModelField, fields.DateField):
    """Represent the stored fields of a date field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import DateField
        >>> DateField.__name__
        'DateField'
    """


class DateTimeField(IModelField, fields.DateTimeField):
    """Represent the stored fields of a date time field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import DateTimeField
        >>> DateTimeField.__name__
        'DateTimeField'
    """


class StringField(IModelField, fields.StringField):
    """Represent the stored fields of a string field record.

    Attributes:
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import StringField
        >>> hasattr(StringField, "LIMITS")
        True
    """

    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.NAME}


# A long text. Its limit is a rule of the table and not a part of the type.
class TextField(IModelField, fields.TextField):
    """Represent the stored fields of a text field record.

    Attributes:
        COLUMN (Text): Named value for column.
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import TextField
        >>> hasattr(TextField, "COLUMN")
        True
    """

    COLUMN = Text()
    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.PARAGRAPH}


class EmailField(IModelField, fields.EmailField):
    """Represent the stored fields of a email field record.

    Attributes:
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import EmailField
        >>> hasattr(EmailField, "LIMITS")
        True
    """

    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.EMAIL}


class URLField(IModelField, fields.URLField):
    """Represent the stored fields of a URL field record.

    Attributes:
        LIMITS (ClassVar[dict[str, Any]]): Named value for limits.

    Methods:
        None.

    Example:
        >>> from models.fields import URLField
        >>> hasattr(URLField, "LIMITS")
        True
    """

    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.URL}


class UUIDField(IModelField, fields.URNField):
    """Represent the stored fields of a UUID field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import UUIDField
        >>> UUIDField.__name__
        'UUIDField'
    """


class JSONField(IModelField, fields.JSONField):
    """Represent the stored fields of a JSON field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import JSONField
        >>> JSONField.__name__
        'JSONField'
    """


# Left out when the model is printed or logged.
class SecretField(IModelField, fields.SecretField):
    """Represent the stored fields of a secret field record.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from models.fields import SecretField
        >>> SecretField.__name__
        'SecretField'
    """


class BinaryField(SecretField):
    """Represent the stored fields of a binary field record.

    Attributes:
        COLUMN (LargeBinary): Named value for column.

    Methods:
        None.

    Example:
        >>> from models.fields import BinaryField
        >>> hasattr(BinaryField, "COLUMN")
        True
    """

    COLUMN = LargeBinary()


__all__ = [
    "BinaryField",
    "BooleanField",
    "DateField",
    "DateTimeField",
    "DecimalField",
    "EmailField",
    "FloatField",
    "ForeignKeyField",
    "IModelField",
    "IntegerField",
    "JSONField",
    "MoneyField",
    "SecretField",
    "SmallIntegerField",
    "StringField",
    "TextField",
    "URLField",
    "UUIDField",
]
