import enum
import ipaddress
import types
import typing
import uuid
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any, ClassVar, Final

from pydantic import ConfigDict, TypeAdapter, ValidationError
from pydantic.fields import FieldInfo
from pydantic.networks import _BaseMultiHostUrl, _BaseUrl
from pydantic_core import MultiHostUrl, PydanticCustomError, PydanticKnownError, Url
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    ColumnElement,
    Date,
    DateTime,
    Double,
    Float,
    Integer,
    LargeBinary,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    Uuid,
    and_,
    cast,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, REAL
from sqlalchemy.types import TypeDecorator, TypeEngine


# Checks a value with the limits that the field of the model has, whoever writes it.
class ColumnCheck:
    LIMITS: ClassVar[tuple[str, ...]] = (
        "min_length",
        "max_length",
        "ge",
        "gt",
        "le",
        "lt",
        "multiple_of",
    )
    # What each kind of column holds. JSON and the like take any value.
    PYTHON: ClassVar[dict[type, type]] = {
        BigInteger: int,
        Integer: int,
        SmallInteger: int,
        Boolean: bool,
        Float: float,
        Double: float,
        REAL: float,
        Numeric: Decimal,
        String: str,
        Text: str,
        LargeBinary: bytes,
        Uuid: uuid.UUID,
        Date: date,
        DateTime: datetime,
        Time: time,
    }
    BITS: ClassVar[dict[type, int]] = {SmallInteger: 15, Integer: 31, BigInteger: 63}
    AS_TEXT: Final[tuple[type, ...]] = (
        uuid.UUID,
        ipaddress.IPv4Address,
        ipaddress.IPv6Address,
        ipaddress.IPv4Network,
        ipaddress.IPv6Network,
    )
    URLS: Final[tuple[type, ...]] = (Url, MultiHostUrl, _BaseUrl, _BaseMultiHostUrl)

    def __init__(
        self,
        name: str,
        field: FieldInfo,
        kind: TypeEngine[Any],
        nullable: bool,
    ) -> None:
        # The shared fields load after the abstractions.
        from utilities.pydantic import IField

        self.name = name
        python = self.PYTHON.get(type(kind), Any)
        self.python = list[Any] if isinstance(kind, ARRAY) else python
        bits = self.BITS.get(type(kind))
        limits = self.limits(field)
        rules: dict[str, Any] = {} if bits is None else {"ge": -(2**bits), "le": 2**bits - 1}
        if isinstance(kind, String) and kind.length:
            rules["max_length"] = kind.length
        rules.update(limits)
        rules["allow_empty"] = not limits.get("min_length")
        rules["choices"] = self._choices(field)
        self.field = IField.create(rules)
        self.adapter: TypeAdapter[Any] = TypeAdapter(
            self.python | None if nullable else self.python,
            config=ConfigDict(coerce_numbers_to_str=True),
        )

    def __call__(self, value: Any) -> Any:
        from exceptions.http.column_value import ColumnValueException

        try:
            return self.field.validate(self._plain(value), self.adapter.validate_python)
        except ValidationError as error:
            reason = error.errors(include_url=False, include_input=False)[0]["msg"]
        except (PydanticCustomError, PydanticKnownError) as error:
            reason = error.message()
        # Raised here, so that the refused value is not kept as the cause.
        raise ColumnValueException(field=self.name, reason=reason)

    @classmethod
    def limits(cls, field: FieldInfo) -> dict[str, Any]:
        return {
            name: getattr(item, name)
            for item in field.metadata
            for name in cls.LIMITS
            if getattr(item, name, None) is not None
        }

    # The rules of the table, for the limits that are not a part of the type.
    @classmethod
    def constraints(cls, column: Column[Any], field: FieldInfo) -> dict[str, ColumnElement[bool]]:
        kind = column.type.kind
        limits = cls.limits(field)
        rules: dict[str, ColumnElement[bool]] = {}
        if isinstance(kind, (String, LargeBinary)):
            length = func.octet_length(column) if isinstance(kind, LargeBinary) else func.char_length(column)
            if "min_length" in limits:
                rules["minimum"] = length >= limits["min_length"]
            if "max_length" in limits and (not kind.length or kind.length > limits["max_length"]):
                rules["length"] = length <= limits["max_length"]
        comparisons = {"ge": column.__ge__, "gt": column.__gt__, "le": column.__le__, "lt": column.__lt__}
        ranges = [compare(limits[name]) for name, compare in comparisons.items() if name in limits]
        if ranges:
            rules["range"] = and_(*ranges)
        if "multiple_of" in limits:
            number = cast(column, Numeric) if isinstance(kind, Float) else column
            rules["multiple"] = number % limits["multiple_of"] == 0
        choices = cls._choices(field)
        if choices:
            rules["choices"] = column.in_(choices)
        return rules

    @staticmethod
    def _choices(field: FieldInfo) -> list[Any] | None:
        kind = field.annotation
        if typing.get_origin(kind) in (typing.Union, types.UnionType):
            kind = next((item for item in typing.get_args(kind) if item is not type(None)), None)
        if typing.get_origin(kind) is typing.Literal:
            return list(typing.get_args(kind))
        if isinstance(kind, type) and issubclass(kind, enum.Enum):
            return [item.value for item in kind]
        return None

    # PostgreSQL would convert these by itself, and pydantic does not.
    def _plain(self, value: Any) -> Any:
        if isinstance(value, enum.Enum):
            value = value.value
        if isinstance(value, self.URLS) or (self.python is str and isinstance(value, self.AS_TEXT)):
            return str(value)
        if self.python is date and isinstance(value, datetime):
            return value.date()
        return value


# The type of a column that checks what is written to it. The check comes first, then SQLAlchemy
# converts the value. What is searched for goes unchecked: nothing is found for a value that no
# row can have.
class CheckedType(TypeDecorator[Any]):
    impl = Text
    cache_ok = True

    def __init__(self, kind: TypeEngine[Any], check: ColumnCheck) -> None:
        super().__init__()
        self.impl = kind
        self.kind = kind
        self.check = check

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        return self.check(value)

    def coerce_compared_value(self, op: Any, value: Any) -> Any:
        return self.kind.coerce_compared_value(op, value)
