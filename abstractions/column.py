import types
from datetime import date, datetime, time
from decimal import Decimal
from enum import Enum
from typing import Any, Literal, Union, get_args, get_origin
from uuid import UUID

from pydantic import BaseModel
from pydantic.fields import FieldInfo
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Double,
    LargeBinary,
    Numeric,
    Text,
    Time,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeEngine

COLUMN_TYPES: dict[type, TypeEngine[Any]] = {
    bool: Boolean(),
    int: BigInteger(),
    float: Double(),
    Decimal: Numeric(),
    str: Text(),
    bytes: LargeBinary(),
    datetime: DateTime(timezone=True),
    date: Date(),
    time: Time(),
    UUID: Uuid(),
    dict: JSONB(),
    list: JSONB(),
}


def column_for(name: str, field: FieldInfo) -> Column[Any]:
    annotation, nullable = _without_none(field.annotation)
    # Annotated[str, String(80)] picks the type; otherwise it follows from the annotation.
    chosen = next((item for item in field.metadata if isinstance(item, TypeEngine)), None)
    kind = chosen if chosen is not None else _column_type(name, annotation)
    return Column(name, kind, primary_key=name == "id", nullable=nullable and name != "id")


def _without_none(annotation: Any) -> tuple[Any, bool]:
    if get_origin(annotation) not in (Union, types.UnionType):
        return annotation, False
    options = [item for item in get_args(annotation) if item is not type(None)]
    nullable = len(options) < len(get_args(annotation))
    return (options[0] if len(options) == 1 else annotation), nullable


def _column_type(name: str, annotation: Any) -> TypeEngine[Any]:
    origin = get_origin(annotation) or annotation
    if origin is Literal:
        origin = type(get_args(annotation)[0])
    if isinstance(origin, type):
        if issubclass(origin, BaseModel):
            return JSONB()
        if issubclass(origin, Enum):
            origin = type(next(iter(origin)).value)
        if origin in COLUMN_TYPES:
            return COLUMN_TYPES[origin]
    raise TypeError(f"No column type for {name}; write it as Annotated[<type>, <SQLAlchemy type>]")
