"""Define column options for column.

Import ColumnOptions, column_for, constraints_for from abstractions.column.

Class:
    ColumnOptions: Define column options for column.

Method:
    column_for(name, field) (Column[Any]): Return column for.
    constraints_for(table, name, field, column) (list[CheckConstraint]): Return constraints for.

Var:
    COLUMN_TYPES (dict[type, TypeEngine[Any]]): Named value for column types.

Example:
    None.
"""

import types
from dataclasses import dataclass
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
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Double,
    ForeignKey,
    LargeBinary,
    Numeric,
    String,
    Text,
    Time,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeEngine

from abstractions.column_check import CheckedType, ColumnCheck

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


@dataclass(frozen=True)
class ColumnOptions:
    """Define column options for column.

    Attributes:
        references (str | None): References.
        unique (bool): Unique.

    Methods:
        None.

    Example:
        None.
    """

    references: str | None = None
    unique: bool = False


# What is written to the column is checked with the limits of the field.
def column_for(name: str, field: FieldInfo) -> Column[Any]:
    """Return column for.

    Args:
        name (str): Name that identifies the requested item.
        field (FieldInfo): Field.

    Returns:
        Column[Any]: Column for result.

    Raises:
        None.
    """
    annotation, nullable = _without_none(field.annotation)
    # Annotated[str, String(80)] picks the type; otherwise it follows from the annotation.
    chosen = next((item for item in field.metadata if isinstance(item, TypeEngine)), None)
    kind = chosen if chosen is not None else _column_type(name, annotation)
    length = ColumnCheck.limits(field).get("max_length")
    if chosen is None and length and isinstance(kind, Text):
        kind = String(length)
    checked = CheckedType(kind, ColumnCheck(name, field, kind, nullable))
    options = next((item for item in field.metadata if isinstance(item, ColumnOptions)), ColumnOptions())
    keys = [ForeignKey(options.references)] if options.references else []
    return Column(
        name,
        checked,
        *keys,
        primary_key=name == "id",
        nullable=nullable and name != "id",
        unique=options.unique,
    )


# The rules of the table, for the limits that are not a part of the type.
def constraints_for(table: str, name: str, field: FieldInfo, column: Column[Any]) -> list[CheckConstraint]:
    """Return constraints for.

    Args:
        table (str): Table.
        name (str): Name that identifies the requested item.
        field (FieldInfo): Field.
        column (Column[Any]): Column.

    Returns:
        list[CheckConstraint]: Constraints for result.

    Raises:
        None.
    """
    rules = ColumnCheck.constraints(column, field)
    return [CheckConstraint(rule, name=f"{table}_{name}_{about}") for about, rule in rules.items()]


def _without_none(annotation: Any) -> tuple[Any, bool]:
    """Return without none.

    Args:
        annotation (Any): Annotation.

    Returns:
        tuple[Any, bool]: Without none result.

    Raises:
        None.
    """
    if get_origin(annotation) not in (Union, types.UnionType):
        return annotation, False
    options = [item for item in get_args(annotation) if item is not type(None)]
    nullable = len(options) < len(get_args(annotation))
    return (options[0] if len(options) == 1 else annotation), nullable


def _column_type(name: str, annotation: Any) -> TypeEngine[Any]:
    """Return column type.

    Args:
        name (str): Name that identifies the requested item.
        annotation (Any): Annotation.

    Returns:
        TypeEngine[Any]: Column type result.

    Raises:
        TypeError: No column type for name; write it as Annotated[<type>, <SQLAlchemy type>].
    """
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
