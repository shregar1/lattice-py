"""Describe the HTTP contract and access policy of one operation.

Import APIDTO from dtos.middleware.api.

Class:
    APIDTO: Describe the HTTP contract and access policy of one operation.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.api import APIDTO
    >>> from inspect import signature
    >>> 'method' in signature(APIDTO.matches).parameters
    True
"""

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
from utilities.pydantic import BooleanField, DTOField, DictField, IField, IntegerField, ListField, StringField


@cache
def _path_pattern(path: str) -> re.Pattern[str]:
    # "/document/{urn}" matches "/document/" followed by any single value.
    """Return path pattern.

    Args:
        path (str): Location of the target resource.

    Returns:
        re.Pattern[str]: Path pattern result.

    Raises:
        None.
    """
    return re.compile("[^/]+".join(re.escape(part) for part in re.split(r"\{[^/{}]+\}", path)))


class APIDTO(IMiddlewareDTO):
    """Describe the HTTP contract and access policy of one operation.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        path (APIPathDTO): Where the API is.
        method (HTTPMethodField): HTTP method.
        summary (Annotated[str, one_of(APISummary)]): What the API does, in a few words.
        description (APIDescriptionDTO): What an agent reads to choose the API. The API docs show it too.
        tags (list[Annotated[str, one_of(APITag)]]): Business area, one for each API.
        request_model (type[IRequestDTO]): Values the caller sends. With a body, the path values can be missing from it.
        response_model (type[IResponseDTO] | None): What the API answers with. Null for a file, a redirect or plain text.
        status_code (Annotated[int, one_of(HTTPStatus)]): Status of a successful response.
        deprecated (bool): Whether callers should stop using the API.
        responses (dict[int, dict[str, Any]]): Other responses to document, by status.
        response_class (type[Response]): Kind of response, such as JSON or a file.
        operation_id (Annotated[str, one_of(APIOperationKey)]): Name of the API. Different for every API.
        openapi_extra (dict[str, Any]): Anything else to show in the API docs.
        user_types (list[Annotated[str, one_of(UserType)]]): Types of user that may use the API.
        agent_access (AgentAccessDTO): What an agent must be allowed to do to use the API, and which agents may not.
        size (PayloadSizeDTO): Size limits for this API. One left out stays global.
        private_data (str | None): Kind of private record whose staff reads require an audit event.
        whitelist (WhitelistConditionDTO | None): Only these callers may use the API. Left out, it is not restricted.
        url (str): Destination or resource address.
        entity (str): Name used to identify the component within its layer.

    Methods:
        matches(method, path) (bool): Return matches for APIDTO.

    Example:
        >>> from dtos.middleware.api import APIDTO
        >>> from inspect import signature
        >>> 'method' in signature(APIDTO.matches).parameters
        True
    """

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
        """Return the route URL defined by this operation.

        Args:
            None.

        Returns:
            str: Path url returned to the caller.

        Raises:
            None.
        """
        return self.path.url

    def matches(self, method: str, path: str) -> bool:
        """Return matches for APIDTO.

        Args:
            method (str): HTTP verb for the operation.
            path (str): Location of the target resource.

        Returns:
            bool: Whether the matches check succeeds.

        Raises:
            None.
        """
        return method == self.method and _path_pattern(self.url).fullmatch(path) is not None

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
        return "APIDTO"
