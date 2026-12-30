from typing import Annotated
from uuid import UUID

from fastapi import Depends, File, Response, UploadFile

from constants.api.definition import APIDefinition
from constants.layer.orchestrator import Orchestrator
from controllers.abstraction import IController
from decorators.api import api
from dependencies.orchestrator import OrchestratorDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from orchestrator.api.v1.upload import UploadOrchestrator
from utilities.request.context import get_request_context

_UPLOAD = Depends(OrchestratorDependency(Orchestrator.UPLOAD))


class UploadController(IController):
    def __init__(self, upload: UploadOrchestrator = _UPLOAD):
        super().__init__()
        self.upload = upload

    @api(APIDefinition.DOCUMENT_UPLOAD)
    async def handle(
        self, urn: UUID, response: Response, file: Annotated[UploadFile, File()]
    ) -> Envelope[UploadDocumentResponseDTO]:
        result = await self.upload.execute(UploadDocumentRequestDTO(urn=urn, file=file))
        if self.idempotency_key:
            response.headers["Idempotency-Replayed"] = str(
                get_request_context("upload_replayed", False)
            ).lower()
        return result
