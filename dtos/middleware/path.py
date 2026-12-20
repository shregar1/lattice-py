from typing import Annotated

from pydantic import ConfigDict, Field

from constants.api.action import APIAction
from constants.api.base_url import APIBaseURL
from constants.api.resource import APIResource
from constants.api.user import APIUser
from constants.api.version import APIVersion
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import one_of


class APIPathDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    base_url: Annotated[str, one_of(APIBaseURL)]
    # None for an API directly under the base URL.
    version: Annotated[str, one_of(APIVersion)] | None
    user: Annotated[str, one_of(APIUser)] | None = None
    resource: Annotated[str, one_of(APIResource)] | None = None
    # What comes between the resource and the action, such as "{urn}".
    parts: tuple[Annotated[str, Field(pattern=r"^[^/]+$")], ...] = ()
    action: Annotated[str, one_of(APIAction)] | None = None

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
