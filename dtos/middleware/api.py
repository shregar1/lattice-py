import re
from functools import lru_cache
from typing import Annotated, Any

from pydantic import ConfigDict, Field
from starlette.responses import Response

from constants.api.endpoint import APIEndpoint
from constants.api.summary import APISummary
from constants.api.tag import APITag
from constants.http import HTTPStatus
from constants.lookup.user_type import UserType
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import HTTPMethodField, one_of
from dtos.middleware.payload import PayloadSizeDTO
from dtos.middleware.whitelist import WhitelistConditionDTO
from dtos.response.abstraction import IResponseDTO


@lru_cache(maxsize=None)
def _path_pattern(path: str) -> re.Pattern[str]:
    # "/document/{urn}" matches "/document/" followed by any single value.
    return re.compile("[^/]+".join(re.escape(part) for part in re.split(r"\{[^/{}]+\}", path)))


class APIDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    path: Annotated[str, one_of(APIEndpoint)]
    method: HTTPMethodField
    summary: Annotated[str, one_of(APISummary)]
    tags: list[Annotated[str, one_of(APITag)]] = Field(min_length=1)
    response_model: type[IResponseDTO]
    # The status of a successful response.
    status_code: Annotated[int, one_of(HTTPStatus)]
    deprecated: bool
    # The other responses to document, by status.
    responses: dict[int, dict[str, Any]]
    response_class: type[Response]
    # Must be different for every API.
    operation_id: str = Field(min_length=1)
    openapi_extra: dict[str, Any]
    user_types: list[Annotated[str, one_of(UserType)]] = Field(min_length=1)
    # Limits left out stay global.
    size: PayloadSizeDTO = Field(default_factory=PayloadSizeDTO)
    # Only these callers may use the API. Left out, it is not restricted.
    whitelist: WhitelistConditionDTO | None = None

    def matches(self, method: str, path: str) -> bool:
        return method == self.method and _path_pattern(self.path).fullmatch(path) is not None

    @property
    def entity(self) -> str:
        return "APIDTO"
