from typing import Annotated

from pydantic import ConfigDict, Field

from constants.api.action import APIAction
from constants.api.base_url import APIBaseURL
from constants.api.resource import APIResource
from constants.api.user import APIUser
from constants.api.version import APIVersion
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import one_of
from utilities.pydantic import ListField, StringField


class APIPathDTO(IMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "The parts that make up the path of an API."},
    )

    base_url: Annotated[str, one_of(APIBaseURL)] = StringField.output(description="Start of the path")
    version: Annotated[str, one_of(APIVersion)] | None = StringField.output(
        description="Version of the API. Null for an API directly under the base URL."
    )
    user: Annotated[str, one_of(APIUser)] | None = StringField.output(
        default=None, description="Kind of user the API is for"
    )
    resource: Annotated[str, one_of(APIResource)] | None = StringField.output(
        default=None, description="What the API is about"
    )
    parts: tuple[Annotated[str, Field(pattern=r"^[^/]+$")], ...] = ListField.output(
        default=(), description="What comes between the resource and the action, such as {urn}"
    )
    action: Annotated[str, one_of(APIAction)] | None = StringField.output(
        default=None, description="What the API does with it"
    )

    # Without the base URL and the version.
    @property
    def path(self) -> str:
        segments = (self.user, self.resource, *self.parts, self.action)
        return "".join(f"/{segment}" for segment in segments if segment)

    @property
    def url(self) -> str:
        return f"{self.base_url}/{self.version}{self.path}" if self.version else f"{self.base_url}{self.path}"

    @property
    def entity(self) -> str:
        return "APIPathDTO"
