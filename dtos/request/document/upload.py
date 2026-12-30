from uuid import UUID

from fastapi import UploadFile

from dtos.request.document.abstraction import IDocumentRequestDTO


class UploadDocumentRequestDTO(IDocumentRequestDTO):
    urn: UUID
    file: UploadFile

    @property
    def entity(self) -> str:
        return "UploadDocumentRequestDTO"
