from datetime import UTC, datetime
from uuid import UUID

from fastapi import Depends

from constants.api.definition.metadata import DOCUMENT_METADATA, MetadataRequestDTO
from constants.layer.orchestrator import Orchestrator
from controllers.api.v1.abstraction import IV1Controller
from decorators.api import api
from decorators.timer import timer
from dependencies.orchestrator import OrchestratorDependency
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from exceptions.http import NotFoundException
from orchestrator.api.v1.metadata import MetadataOrchestrator
from utilities.request.context import get_request_context

_METADATA = Depends(OrchestratorDependency(Orchestrator.METADATA))


class MetadataController(IV1Controller):
    def __init__(self, metadata: MetadataOrchestrator = _METADATA):
        super().__init__()
        self.metadata = metadata

    @api(DOCUMENT_METADATA)
    @timer("controller")
    async def handle(self, urn: UUID) -> Envelope[UploadDocumentResponseDTO]:
        result = await self.metadata.execute(MetadataRequestDTO(urn=urn))
        if result is None:
            raise NotFoundException("Document not found")
        return Envelope[UploadDocumentResponseDTO](
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key="DOCUMENT_METADATA_SUCCESS",
            response_message="Document metadata retrieved",
            timestamp=datetime.now(UTC),
            data=result,
            errors=[],
        )
