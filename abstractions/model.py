"""Provide common behavior for the model layer.

Import ModelLayer, metadata from abstractions.model.

Class:
    ModelLayer: Provide common behavior for the model layer.

Method:
    None.

Var:
    metadata (MetaData): Additional properties stored with the record.

Example:
    >>> from abstractions.model import ModelLayer
    >>> from inspect import signature
    >>> 'kwargs' in signature(ModelLayer.build).parameters
    True
"""

from abc import abstractmethod
from typing import Any, ClassVar, Self

from pydantic import BaseModel, ConfigDict
from sqlalchemy import MetaData, Table

from abstractions.abstraction import ILayer
from abstractions.column import column_for, constraints_for

# Every table the models describe. A migration tool can read it.
metadata = MetaData()


class ModelLayer(BaseModel, ILayer):
    """Provide common behavior for the model layer.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(**kwargs) (Self): Build model layer.

    Example:
        >>> from abstractions.model import ModelLayer
        >>> from inspect import signature
        >>> 'kwargs' in signature(ModelLayer.build).parameters
        True
    """

    def _log_default(self, field: str) -> None:
        # A database row is never the caller, even when it has URN or tenant fields.
        """Keep database row identifiers out of the caller’s log context.

        Args:
            field (str): Field.

        Returns:
            None.

        Raises:
            None.
        """
        return

    model_config = ConfigDict(from_attributes=True, extra="forbid", validate_assignment=True)

    __tablename__: ClassVar[str] = ""
    __schema__: ClassVar[str] = "public"
    # Built from the fields when the model names its table. Queries are written with it.
    __table__: ClassVar[Table | None] = None

    @classmethod
    def __pydantic_init_subclass__(cls, **kwargs: Any) -> None:
        """Build SQLAlchemy columns and constraints after Pydantic collects model fields.

        Args:
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__pydantic_init_subclass__(**kwargs)
        name = cls.__dict__.get("__tablename__")
        if name:
            columns = [column_for(field_name, field) for field_name, field in cls.model_fields.items()]
            checks = [
                check
                for column in columns
                for check in constraints_for(name, column.name, cls.model_fields[column.name], column)
            ]
            cls.__table__ = Table(name, metadata, *columns, *checks, schema=cls.__schema__)

    @classmethod
    def build(cls, **kwargs: Any) -> Self:
        """Build model layer.

        Args:
            kwargs (Any): Additional keyword arguments.

        Returns:
            Self: Build result for ModelLayer.

        Raises:
            None.
        """
        return cls(**kwargs)

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
