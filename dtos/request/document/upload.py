from dtos.request.document.abstraction import IDocumentRequestDTO


class UploadDocumentRequestDTO(IDocumentRequestDTO):
    file_name: str
    content_type: str
    data: bytes

    @property
    def entity(self) -> str:
        return "UploadDocumentRequestDTO"
