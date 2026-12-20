from datetime import datetime

from dtos.response.document.abstraction import IDocumentResponseDTO


class UploadDocumentResponseDTO(IDocumentResponseDTO):
    urn: str
    file_name: str
    content_type: str
    size_bytes: int
    created_at: datetime

    @property
    def entity(self) -> str:
        return "UploadDocumentResponseDTO"
