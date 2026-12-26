from typing import Annotated
from uuid import UUID

from fastapi import Depends, File, UploadFile

from constants.api.definition import APIDefinition
from constants.layer.orchestrator import Orchestrator
from controllers.abstraction import IController
from decorators.api import api
from dependencies.orchestrator import OrchestratorDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from orchestrator.api.v1.upload import UploadOrchestrator

_UPLOAD = Depends(OrchestratorDependency(Orchestrator.UPLOAD))


class UploadController(IController):
    def __init__(self, upload: UploadOrchestrator = _UPLOAD):
        super().__init__()
        self.upload = upload

    @api(APIDefinition.DOCUMENT_UPLOAD)
    async def handle(
        self, urn: UUID, file: Annotated[UploadFile, File()]
    ) -> Envelope[UploadDocumentResponseDTO]:
        return await self.upload.execute(UploadDocumentRequestDTO(urn=urn, file=file))
