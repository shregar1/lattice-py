from typing import Self

from pydantic import ConfigDict, model_validator

from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.api import APIDTO


class APIDefinitionDTO(IMiddlewareDTO):
    """Validated snapshot of the operations enabled for one application."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    apis: tuple[APIDTO, ...]

    @model_validator(mode="after")
    def unique_operations(self) -> Self:
        if len({api.operation_id for api in self.apis}) != len(self.apis):
            raise ValueError("API operation IDs must be unique")
        if len({(api.method, api.url) for api in self.apis}) != len(self.apis):
            raise ValueError("API routes must be unique")
        return self

    @property
    def entity(self) -> str:
        return "APIDefinitionDTO"
