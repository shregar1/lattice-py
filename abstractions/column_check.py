"""Define column check abstractions types.

Import ColumnCheck, CheckedType from abstractions.column_check.

Class:
    ColumnCheck: Define column check for column check.
    CheckedType: Define checked type behavior for TypeDecorator[Any].

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.column_check import ColumnCheck
    >>> hasattr(ColumnCheck, "LIMITS")
    True
"""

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
    """Define column check for column check.

    Attributes:
        LIMITS (ClassVar[tuple[str, ...]]): Named value for limits.
        PYTHON (ClassVar[dict[type, type]]): Named value for python.
        BITS (ClassVar[dict[type, int]]): Named value for bits.
        AS_TEXT (Final[tuple[type, ...]]): Named value for as text.
        URLS (Final[tuple[type, ...]]): Named value for urls.
        name (str): Name that identifies the requested item.
        python (Any): Python.
        field (Any): Field.
        adapter (TypeAdapter[Any]): Adapter.

    Methods:
        limits(field) (dict[str, Any]): Extract the declared bounds for a database column.
        constraints(column, field) (dict[str, ColumnElement[bool]]): Build database constraints for the field’s declared validation rules.

    Example:
        >>> from abstractions.column_check import ColumnCheck
        >>> hasattr(ColumnCheck, "LIMITS")
        True
    """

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
        """Initialize ColumnCheck.

        Args:
            name (str): Name that identifies the requested item.
            field (FieldInfo): Field.
            kind (TypeEngine[Any]): Kind.
            nullable (bool): Nullable.

        Returns:
            None.

        Raises:
            None.
        """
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
        """Invoke ColumnCheck with the supplied arguments.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value produced by invoking ColumnCheck.

        Raises:
            ColumnValueException: The operation reports column value exception.
        """
        from dependencies.exception import ExceptionDependency
        from exceptions.http.column_value import ColumnValueException

        try:
            return self.field.validate(self._plain(value), self.adapter.validate_python)
        except ValidationError as error:
            reason = error.errors(include_url=False, include_input=False)[0]["msg"]
        except (PydanticCustomError, PydanticKnownError) as error:
            reason = error.message()
        # Raised here, so that the refused value is not kept as the cause.
        raise ExceptionDependency.create(ColumnValueException, field=self.name, reason=reason)

    @classmethod
    def limits(cls, field: FieldInfo) -> dict[str, Any]:
        """Extract the declared bounds for a database column.

        Args:
            field (FieldInfo): Field.

        Returns:
            dict[str, Any]: Limits result for ColumnCheck.

        Raises:
            None.
        """
        return {
            name: getattr(item, name)
            for item in field.metadata
            for name in cls.LIMITS
            if getattr(item, name, None) is not None
        }

    # The rules of the table, for the limits that are not a part of the type.
    @classmethod
    def constraints(cls, column: Column[Any], field: FieldInfo) -> dict[str, ColumnElement[bool]]:
        """Build database constraints for the field’s declared validation rules.

        Args:
            column (Column[Any]): Column.
            field (FieldInfo): Field.

        Returns:
            dict[str, ColumnElement[bool]]: Rules returned to the caller.

        Raises:
            None.
        """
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
        """Return choices for ColumnCheck.

        Args:
            field (FieldInfo): Field.

        Returns:
            list[Any] | None: Choices result for ColumnCheck.

        Raises:
            None.
        """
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
        """Return plain for ColumnCheck.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Plain result for ColumnCheck.

        Raises:
            None.
        """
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
    """Define checked type behavior for TypeDecorator[Any].

    Attributes:
        impl (Any): Impl.
        cache_ok (bool): Cache ok.
        kind (TypeEngine[Any]): Kind.
        check (ColumnCheck): Check.

    Methods:
        process_bind_param(value, dialect) (Any): Process bind param.
        coerce_compared_value(op, value) (Any): Return coerce compared value for CheckedType.

    Example:
        >>> from abstractions.column_check import CheckedType
        >>> from inspect import signature
        >>> 'value' in signature(CheckedType.process_bind_param).parameters
        True
    """

    impl = Text
    cache_ok = True

    def __init__(self, kind: TypeEngine[Any], check: ColumnCheck) -> None:
        """Initialize CheckedType with kind, check.

        Args:
            kind (TypeEngine[Any]): Kind.
            check (ColumnCheck): Check.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.impl = kind
        self.kind = kind
        self.check = check

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        """Process bind param.

        Args:
            value (Any): Value to process.
            dialect (Any): Dialect.

        Returns:
            Any: Process bind param result for CheckedType.

        Raises:
            None.
        """
        return self.check(value)

    def coerce_compared_value(self, op: Any, value: Any) -> Any:
        """Return coerce compared value for CheckedType.

        Args:
            op (Any): Op.
            value (Any): Value to process.

        Returns:
            Any: Coerce compared value result for CheckedType.

        Raises:
            None.
        """
        return self.kind.coerce_compared_value(op, value)
