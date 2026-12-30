from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends, File, Response, UploadFile

from constants.api.definition import APIDefinition
from constants.api.definition.responses import UPLOAD_KEY
from constants.api.message import APIMessage
from constants.layer.orchestrator import Orchestrator
from controllers.api.v1.abstraction import IV1Controller
from decorators.api import api
from decorators.timer import timer
from dependencies.orchestrator import OrchestratorDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from orchestrator.api.v1.upload import UploadOrchestrator
from utilities.request.context import get_request_context

_UPLOAD = Depends(OrchestratorDependency(Orchestrator.UPLOAD))


class UploadController(IV1Controller):
    def __init__(self, upload: UploadOrchestrator = _UPLOAD):
        super().__init__()
        self.upload = upload

    @api(APIDefinition.DOCUMENT_UPLOAD)
    @timer("controller")
    async def handle(
        self, urn: UUID, response: Response, file: Annotated[UploadFile, File()]
    ) -> Envelope[UploadDocumentResponseDTO]:
        result = await self.upload.execute(UploadDocumentRequestDTO(urn=urn, file=file))
        if self.idempotency_key:
            response.headers["Idempotency-Replayed"] = str(
                get_request_context("upload_replayed", False)
            ).lower()
        return Envelope[UploadDocumentResponseDTO](
            data=result,
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key=UPLOAD_KEY,
            response_message=APIMessage.DOCUMENT_UPLOADED,
            errors=[],
            timestamp=datetime.now(UTC),
        )
