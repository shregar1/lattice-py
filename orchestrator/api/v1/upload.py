from datetime import UTC, datetime

from fastapi import Depends

from constants.api.definition.responses import UPLOAD_KEY
from constants.api.message import APIMessage
from constants.layer.service import Service
from dependencies.service import ServiceDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from orchestrator.abstraction import IOrchestrator
from services.upload import UploadService
from utilities.request.context import get_request_context

_SERVICE = Depends(ServiceDependency(Service.UPLOAD))


class UploadOrchestrator(IOrchestrator):
    def __init__(self, service: UploadService = _SERVICE):
        super().__init__()
        self.service = service

    async def execute(self, request: UploadDocumentRequestDTO) -> Envelope[UploadDocumentResponseDTO]:
        return Envelope[UploadDocumentResponseDTO](
            data=await self.service.run(request),
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key=UPLOAD_KEY,
            response_message=APIMessage.DOCUMENT_UPLOADED,
            errors=[],
            timestamp=datetime.now(UTC),
        )
