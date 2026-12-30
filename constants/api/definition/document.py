from typing import Final

from fastapi.responses import JSONResponse

from constants.api.agent_access import APIAgentAccess
from constants.api.definition.abstraction import IDefinitionAPIConstant
from constants.api.definition.responses import APIResponses
from constants.api.description import APIDescription
from constants.api.operation_key import APIOperationKey
from constants.api.path import APIPath
from constants.api.size import APISize
from constants.api.summary import APISummary
from constants.api.tag import APITag
from constants.http import HTTPMethod, HTTPStatus
from constants.lookup.user_type import UserType
from dtos.middleware.api import APIDTO
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope


class DocumentAPI(IDefinitionAPIConstant):
    DOCUMENT_UPLOAD: Final[APIDTO] = APIDTO(
        method=HTTPMethod.POST,
        path=APIPath.ADMIN_DOCUMENT_UPLOAD,
        summary=APISummary.DOCUMENT_UPLOAD,
        description=APIDescription.DOCUMENT_UPLOAD,
        tags=[APITag.DOCUMENT],
        request_model=UploadDocumentRequestDTO,
        response_model=Envelope[UploadDocumentResponseDTO],
        status_code=HTTPStatus.CREATED,
        deprecated=False,
        responses=APIResponses.DOCUMENT_UPLOAD,
        response_class=JSONResponse,
        operation_id=APIOperationKey.DOCUMENT_UPLOAD,
        openapi_extra={},
        user_types=[UserType.ADMIN],
        agent_access=APIAgentAccess.NOT_ALLOWED,
        size=APISize.DOCUMENT_UPLOAD,
        # whitelist=WhitelistConditionDTO(tenant_ids=["tenant-urn"], ips=["10.0.0.0/8"]),
    )

    @property
    def entity(self) -> str:
        return "DocumentAPI"
