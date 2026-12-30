"""Provide common behavior for the DTO layer.

Import DTOLayer from abstractions.dto.

Class:
    DTOLayer: Provide common behavior for the DTO layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.dto import DTOLayer
    >>> from inspect import signature
    >>> 'kwargs' in signature(DTOLayer.build).parameters
    True
"""

from abc import ABC, abstractmethod
from typing import Any, Self

from pydantic import BaseModel, ConfigDict


class DTOLayer(BaseModel, ABC):
    """Provide common behavior for the DTO layer.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(**kwargs) (Self): Construct a validated instance from the supplied fields.

    Example:
        >>> from abstractions.dto import DTOLayer
        >>> from inspect import signature
        >>> 'kwargs' in signature(DTOLayer.build).parameters
        True
    """

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @classmethod
    def build(cls, **kwargs: Any) -> Self:
        """Construct a validated instance from the supplied fields.

        Args:
            kwargs (Any): Additional keyword arguments.

        Returns:
            Self: Build result for DTOLayer.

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
