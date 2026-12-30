from fastapi import Depends

from constants.api.definition.metadata import MetadataRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from services.abstraction import IRequestService
from services.upload import Records, get_records
from utilities.request.context import get_request_context

_RECORDS = Depends(get_records)


class MetadataService(IRequestService):
    def __init__(self, records: Records = _RECORDS):
        super().__init__()
        self.records = records

    async def run(self, request: MetadataRequestDTO) -> UploadDocumentResponseDTO | None:
        owner = get_request_context("user_urn")
        if not owner:
            return None
        row = await self.records.find_by_urn(str(request.urn))
        if row is None or row.owner != owner or row.tenant_urn != get_request_context("tenant_urn"):
            return None
        return UploadDocumentResponseDTO(
            urn=str(request.urn),
            file_name=row.file_name,
            content_type=row.content_type,
            size_bytes=row.size_bytes,
            created_at=row.created_at,
        )
