"""Represent upload document response data exchanged between layers.

Import UploadDocumentResponseDTO from dtos.response.document.upload.

Class:
    UploadDocumentResponseDTO: Represent upload document response data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.response.document.upload import UploadDocumentResponseDTO
    >>> 'urn' in UploadDocumentResponseDTO.model_fields
    True
"""

from datetime import datetime

from pydantic import ConfigDict

from dtos.response.document.abstraction import IDocumentResponseDTO
from utilities.pydantic import CountField, CreatedAtField, StringField, URNField


class UploadDocumentResponseDTO(IDocumentResponseDTO):
    """Represent upload document response data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        urn (str): The document.
        file_name (str): Name of the file.
        content_type (str): Type of the file.
        size_bytes (int): Size in bytes.
        created_at (datetime): Time the record was created.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.response.document.upload import UploadDocumentResponseDTO
        >>> 'urn' in UploadDocumentResponseDTO.model_fields
        True
    """

    model_config = ConfigDict(json_schema_extra={"description": "The document that was uploaded."})

    urn: str = URNField.output(description="The document")
    file_name: str = StringField.output(description="Name of the file", examples=["resume.pdf"])
    content_type: str = StringField.output(description="Type of the file", examples=["application/pdf"])
    size_bytes: int = CountField.output(description="Size in bytes", examples=[20480])
    created_at: datetime = CreatedAtField.output()

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "UploadDocumentResponseDTO"
