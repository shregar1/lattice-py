import re
from functools import cache
from typing import Annotated, Any

from pydantic import ConfigDict, Field
from starlette.responses import Response

from constants.api.operation_key import APIOperationKey
from constants.api.summary import APISummary
from constants.api.tag import APITag
from constants.http import HTTPStatus
from constants.lookup.user_type import UserType
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.agent import AgentAccessDTO
from dtos.middleware.description import APIDescriptionDTO
from dtos.middleware.field import HTTPMethodField, one_of
from dtos.middleware.path import APIPathDTO
from dtos.middleware.payload import PayloadSizeDTO
from dtos.middleware.whitelist import WhitelistConditionDTO
from dtos.request.abstraction import IRequestDTO
from dtos.response.abstraction import IResponseDTO


@cache
def _path_pattern(path: str) -> re.Pattern[str]:
    # "/document/{urn}" matches "/document/" followed by any single value.
    return re.compile("[^/]+".join(re.escape(part) for part in re.split(r"\{[^/{}]+\}", path)))


class APIDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: APIPathDTO
    method: HTTPMethodField
    summary: Annotated[str, one_of(APISummary)]
    # What an agent reads to choose the API.
    description: APIDescriptionDTO
    # The business area, one for each API.
    tags: list[Annotated[str, one_of(APITag)]] = Field(min_length=1, max_length=1)
    # The values the caller sends. With a body, the path values can be missing from it.
    request_model: type[IRequestDTO]
    # None for a file, a redirect or plain text.
    response_model: type[IResponseDTO] | None
    # The status of a successful response.
    status_code: Annotated[int, one_of(HTTPStatus)]
    deprecated: bool
    # The other responses to document, by status.
    responses: dict[int, dict[str, Any]]
    response_class: type[Response]
    # Must be different for every API.
    operation_id: Annotated[str, one_of(APIOperationKey)]
    openapi_extra: dict[str, Any]
    user_types: list[Annotated[str, one_of(UserType)]] = Field(min_length=1)
    # What an agent needs to be allowed to do to use the API, and which agents may not.
    agent_access: AgentAccessDTO
    # Limits left out stay global.
    size: PayloadSizeDTO = Field(default_factory=PayloadSizeDTO)
    # Only these callers may use the API. Left out, it is not restricted.
    whitelist: WhitelistConditionDTO | None = None

    @property
    def url(self) -> str:
        return self.path.url

    def matches(self, method: str, path: str) -> bool:
        return method == self.method and _path_pattern(self.url).fullmatch(path) is not None

    @property
    def entity(self) -> str:
        return "APIDTO"
