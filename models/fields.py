from typing import Any, ClassVar

from sqlalchemy import REAL, BigInteger, LargeBinary, Numeric, SmallInteger, Text
from sqlalchemy.types import TypeEngine

from abstractions.column import ColumnOptions
from constants.db.limit import DBLimit
from utilities import pydantic as fields


# The fields of a model, one for each kind of column. A field says what the column is and what it
# holds, once: pydantic checks it when the model is made, and the column checks it again when it is
# written. Only what the column itself limits belongs here. The rules of a form go on its DTO.
class IModelField(fields.IField):
    # The type of the column, when the annotation does not say it.
    COLUMN: ClassVar[TypeEngine[Any] | None] = None
    LIMITS: ClassVar[dict[str, Any]] = {}

    def __new__(cls, default: Any = ..., *, unique: bool = False, **options: Any) -> Any:
        field = cls.output(default, **{**cls.LIMITS, **options})
        if cls.COLUMN is not None:
            field.metadata = [*field.metadata, cls.COLUMN]
        if unique:
            field.metadata.append(ColumnOptions(unique=True))
        return field


class IntegerField(IModelField, fields.IntegerField):
    COLUMN = BigInteger()


class SmallIntegerField(IModelField, fields.IntegerField):
    COLUMN = SmallInteger()


class ForeignKeyField(IntegerField, fields.IDField):
    def __new__(cls, default: Any = ..., *, references: str, unique: bool = False, **options: Any) -> Any:
        if not references.strip() or "." not in references:
            raise ValueError("Use a qualified foreign key target such as public.user.id")
        field = super().__new__(cls, default, **options)
        field.metadata.append(ColumnOptions(references=references, unique=unique))
        return field


class FloatField(IModelField, fields.FloatField):
    COLUMN = REAL()


class DecimalField(IModelField, fields.DecimalField):
    COLUMN = Numeric()


class MoneyField(DecimalField):
    LIMITS: ClassVar[dict[str, Any]] = {"ge": 0, "le": DBLimit.MONEY}


class BooleanField(IModelField, fields.BooleanField):
    pass


class DateField(IModelField, fields.DateField):
    pass


class DateTimeField(IModelField, fields.DateTimeField):
    pass


class StringField(IModelField, fields.StringField):
    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.NAME}


# A long text. Its limit is a rule of the table and not a part of the type.
class TextField(IModelField, fields.TextField):
    COLUMN = Text()
    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.PARAGRAPH}


class EmailField(IModelField, fields.EmailField):
    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.EMAIL}


class URLField(IModelField, fields.URLField):
    LIMITS: ClassVar[dict[str, Any]] = {"max_length": DBLimit.URL}


class UUIDField(IModelField, fields.URNField):
    pass


class JSONField(IModelField, fields.JSONField):
    pass


# Left out when the model is printed or logged.
class SecretField(IModelField, fields.SecretField):
    pass


class BinaryField(SecretField):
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
