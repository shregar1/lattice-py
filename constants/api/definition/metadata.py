"""Optional read contract shared by the API and MCP server."""

from uuid import UUID

from fastapi.responses import JSONResponse

from constants.api.agent_access import APIAgentAccess
from constants.api.base_url import APIBaseURL
from constants.api.definition.responses import APIResponses
from constants.api.operation_key import APIOperationKey
from constants.api.resource import APIResource
from constants.api.summary import APISummary
from constants.api.tag import APITag
from constants.api.user import APIUser
from constants.api.version import APIVersion
from constants.http import HTTPMethod, HTTPStatus
from constants.lookup.user_type import UserType
from dtos.middleware.api import APIDTO
from dtos.middleware.description import APIDescriptionDTO
from dtos.middleware.path import APIPathDTO
from dtos.request.abstraction import IRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope

DOCUMENT_READ_ENV = "LATTICE_DOCUMENT_READ"


class MetadataRequestDTO(IRequestDTO):
    urn: UUID

    @property
    def entity(self) -> str:
        return "MetadataRequestDTO"


DOCUMENT_METADATA = APIDTO(
    method=HTTPMethod.GET,
    path=APIPathDTO(
        base_url=APIBaseURL.API,
        version=APIVersion.V1,
        user=APIUser.ADMIN,
        resource=APIResource.DOCUMENT,
        parts=("{urn}",),
    ),
    summary=APISummary.DOCUMENT_METADATA,
    description=APIDescriptionDTO(
        does="Reads metadata for a document owned by the signed-in administrator.",
        use_when="The user supplies an existing document UUID and wants its details.",
        avoid_when="The user needs the file contents or wants to upload a new document.",
        result="The document UUID, filename, media type, size in bytes and upload time.",
    ),
    tags=[APITag.DOCUMENT],
    request_model=MetadataRequestDTO,
    response_model=Envelope[UploadDocumentResponseDTO],
    status_code=HTTPStatus.OK,
    deprecated=False,
    responses={
        **{
            status: response
            for status, response in APIResponses.ERRORS.items()
            if status in (400, 401, 403, 422, 429, 500, 503)
        },
        404: {"description": "No matching document for this account", "model": Envelope[dict]},
    },
    response_class=JSONResponse,
    operation_id=APIOperationKey.DOCUMENT_METADATA,
    openapi_extra={},
    user_types=[UserType.ADMIN],
    agent_access=APIAgentAccess.READ,
    private_data="DOCUMENT_METADATA",
)
