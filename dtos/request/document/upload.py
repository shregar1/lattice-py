from uuid import UUID

from fastapi import UploadFile

from dtos.request.abstraction import IRequestDTO


class UploadDocumentRequestDTO(IRequestDTO):
    urn: UUID
    file: UploadFile

    @property
    def entity(self) -> str:
        return "UploadDocumentRequestDTO"
