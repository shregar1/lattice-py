"""Validated snapshot of the operations enabled for one application.

Import APIDefinitionDTO from dtos.middleware.api_definition.

Class:
    APIDefinitionDTO: Validated snapshot of the operations enabled for one application.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.api_definition import APIDefinitionDTO
    >>> callable(APIDefinitionDTO.unique_operations)
    True
"""

from typing import Self

from pydantic import ConfigDict, model_validator

from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.api import APIDTO


class APIDefinitionDTO(IMiddlewareDTO):
    """Validated snapshot of the operations enabled for one application.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        apis (tuple[APIDTO, ...]): Apis.
        entity (str): Name used to identify the component within its layer.

    Methods:
        unique_operations() (Self): Reject duplicate API registrations during declaration validation.

    Example:
        >>> from dtos.middleware.api_definition import APIDefinitionDTO
        >>> callable(APIDefinitionDTO.unique_operations)
        True
    """

    model_config = ConfigDict(extra="forbid", frozen=True)
    apis: tuple[APIDTO, ...]

    @model_validator(mode="after")
    def unique_operations(self) -> Self:
        """Reject duplicate API registrations during declaration validation.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            ValueError: API operation IDs must be unique. API routes must be unique.
        """
        if len({api.operation_id for api in self.apis}) != len(self.apis):
            raise ValueError("API operation IDs must be unique")
        if len({(api.method, api.url) for api in self.apis}) != len(self.apis):
            raise ValueError("API routes must be unique")
        return self

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "APIDefinitionDTO"
