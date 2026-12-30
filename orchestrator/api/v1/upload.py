from fastapi import Depends

from constants.layer.service import Service
from dependencies.service import ServiceDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from orchestrator.api.v1.abstraction import IV1Orchestrator
from services.upload import UploadService

_SERVICE = Depends(ServiceDependency(Service.UPLOAD))


class UploadOrchestrator(IV1Orchestrator):
    def __init__(self, service: UploadService = _SERVICE):
        super().__init__()
        self.service = service

    async def execute(self, request: UploadDocumentRequestDTO) -> UploadDocumentResponseDTO:
        return await self.service.run(request)
