from datetime import datetime

from pydantic import ConfigDict

from dtos.response.document.abstraction import IDocumentResponseDTO
from utilities.pydantic import CountField, CreatedAtField, StringField, URNField


class UploadDocumentResponseDTO(IDocumentResponseDTO):
    model_config = ConfigDict(json_schema_extra={"description": "The document that was uploaded."})

    urn: str = URNField.output(description="The document")
    file_name: str = StringField.output(description="Name of the file", examples=["resume.pdf"])
    content_type: str = StringField.output(
        description="Type of the file", examples=["application/pdf"]
    )
    size_bytes: int = CountField.output(description="Size in bytes", examples=[20480])
    created_at: datetime = CreatedAtField.output()

    @property
    def entity(self) -> str:
        return "UploadDocumentResponseDTO"
