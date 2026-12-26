import re
from functools import cache
from typing import Annotated, Any

from pydantic import ConfigDict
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
from utilities.pydantic import BooleanField, DictField, DTOField, IField, IntegerField, ListField, StringField


@cache
def _path_pattern(path: str) -> re.Pattern[str]:
    # "/document/{urn}" matches "/document/" followed by any single value.
    return re.compile("[^/]+".join(re.escape(part) for part in re.split(r"\{[^/{}]+\}", path)))


class APIDTO(IMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid", frozen=True, json_schema_extra={"description": "Everything that defines one API."}
    )

    path: APIPathDTO = DTOField.output(description="Where the API is")
    method: HTTPMethodField = StringField.output(description="HTTP method", examples=["GET"])
    summary: Annotated[str, one_of(APISummary)] = StringField.output(
        description="What the API does, in a few words"
    )
    description: APIDescriptionDTO = DTOField.output(
        description="What an agent reads to choose the API. The API docs show it too."
    )
    tags: list[Annotated[str, one_of(APITag)]] = ListField.output(
        min_length=1, max_length=1, description="Business area, one for each API"
    )
    request_model: type[IRequestDTO] = IField.output(
        description="Values the caller sends. With a body, the path values can be missing from it."
    )
    response_model: type[IResponseDTO] | None = IField.output(
        description="What the API answers with. Null for a file, a redirect or plain text."
    )
    status_code: Annotated[int, one_of(HTTPStatus)] = IntegerField.output(
        description="Status of a successful response", examples=[200]
    )
    deprecated: bool = BooleanField.output(description="Whether callers should stop using the API")
    responses: dict[int, dict[str, Any]] = DictField.output(
        description="Other responses to document, by status"
    )
    response_class: type[Response] = IField.output(description="Kind of response, such as JSON or a file")
    operation_id: Annotated[str, one_of(APIOperationKey)] = StringField.output(
        description="Name of the API. Different for every API."
    )
    openapi_extra: dict[str, Any] = DictField.output(description="Anything else to show in the API docs")
    user_types: list[Annotated[str, one_of(UserType)]] = ListField.output(
        min_length=1, description="Types of user that may use the API"
    )
    agent_access: AgentAccessDTO = DTOField.output(
        description="What an agent must be allowed to do to use the API, and which agents may not"
    )
    size: PayloadSizeDTO = DTOField.output(
        default_factory=PayloadSizeDTO, description="Size limits for this API. One left out stays global."
    )
    private_data: str | None = StringField.output(
        default=None,
        min_length=1,
        description="Kind of private record whose staff reads require an audit event",
    )
    whitelist: WhitelistConditionDTO | None = DTOField.output(
        default=None, description="Only these callers may use the API. Left out, it is not restricted."
    )

    @property
    def url(self) -> str:
        return self.path.url

    def matches(self, method: str, path: str) -> bool:
        return method == self.method and _path_pattern(self.url).fullmatch(path) is not None

    @property
    def entity(self) -> str:
        return "APIDTO"
