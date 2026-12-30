"""Represent upload document request data exchanged between layers.

Import UploadDocumentRequestDTO from dtos.request.document.upload.

Class:
    UploadDocumentRequestDTO: Represent upload document request data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.request.document.upload import UploadDocumentRequestDTO
    >>> 'urn' in UploadDocumentRequestDTO.model_fields
    True
"""

from uuid import UUID

from fastapi import UploadFile

from dtos.request.document.abstraction import IDocumentRequestDTO


class UploadDocumentRequestDTO(IDocumentRequestDTO):
    """Represent upload document request data exchanged between layers.

    Attributes:
        urn (UUID): Stable resource or transaction identifier.
        file (UploadFile): File supplied for processing.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.request.document.upload import UploadDocumentRequestDTO
        >>> 'urn' in UploadDocumentRequestDTO.model_fields
        True
    """

    urn: UUID
    file: UploadFile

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
        return "UploadDocumentRequestDTO"
