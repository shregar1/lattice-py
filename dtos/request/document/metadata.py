"""Represent metadata request data exchanged between layers.

Import MetadataRequestDTO from dtos.request.document.metadata.

Class:
    MetadataRequestDTO: Represent metadata request data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.request.document.metadata import MetadataRequestDTO
    >>> 'urn' in MetadataRequestDTO.model_fields
    True
"""

from uuid import UUID

from dtos.request.document.abstraction import IDocumentRequestDTO


class MetadataRequestDTO(IDocumentRequestDTO):
    """Represent metadata request data exchanged between layers.

    Attributes:
        urn (UUID): Stable resource or transaction identifier.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.request.document.metadata import MetadataRequestDTO
        >>> 'urn' in MetadataRequestDTO.model_fields
        True
    """

    urn: UUID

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
        return "MetadataRequestDTO"
