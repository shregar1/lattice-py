from datetime import UTC, datetime
from uuid import UUID

from fastapi import Request

from constants.api.definition.metadata import DOCUMENT_METADATA
from controllers.abstraction import IController
from decorators.api import api
from dtos.response.document.upload import UploadDocumentResponseDTO
from dtos.response.envelope import Envelope
from exceptions.http import NotFoundException
from utilities.request.context import get_request_context


class MetadataController(IController):
    """Opt-in read operation. The repository enforces owner and tenant filters."""

    @api(DOCUMENT_METADATA)
    async def handle(self, urn: UUID, request: Request) -> Envelope[UploadDocumentResponseDTO]:
        row = await request.app.state.records.find_by_urn(str(urn))
        if (
            row is None
            or row.owner != get_request_context("user_urn")
            or row.tenant_urn != get_request_context("tenant_urn")
        ):
            raise NotFoundException("Document not found")
        return Envelope[UploadDocumentResponseDTO](
            transaction_urn=get_request_context("urn"),
            reference_urn=get_request_context("reference_urn"),
            status="SUCCESS",
            response_key="DOCUMENT_METADATA_SUCCESS",
            response_message="Document metadata retrieved",
            timestamp=datetime.now(UTC),
            data=UploadDocumentResponseDTO(
                urn=str(urn),
                file_name=row.file_name,
                content_type=row.content_type,
                size_bytes=row.size_bytes,
                created_at=row.created_at,
            ),
            errors=[],
        )
