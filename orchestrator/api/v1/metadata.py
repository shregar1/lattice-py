from fastapi import Depends

from constants.api.definition.metadata import MetadataRequestDTO
from constants.layer.service import Service
from dependencies.service import ServiceDependency
from dtos.response.document.upload import UploadDocumentResponseDTO
from orchestrator.api.v1.abstraction import IV1Orchestrator
from services.metadata import MetadataService

_SERVICE = Depends(ServiceDependency(Service.METADATA))


class MetadataOrchestrator(IV1Orchestrator):
    def __init__(self, service: MetadataService = _SERVICE):
        super().__init__()
        self.service = service

    async def execute(self, request: MetadataRequestDTO) -> UploadDocumentResponseDTO | None:
        return await self.service.run(request)
