"""Define the common interface for dtos.response.document.

Extend IDocumentResponseDTO when adding implementations to dtos.response.document.

Class:
    IDocumentResponseDTO: Define the shared document response DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.response.document.abstraction import IDocumentResponseDTO
    >>> IDocumentResponseDTO.__name__
    'IDocumentResponseDTO'
"""

from dtos.response.abstraction import IResponseDTO


class IDocumentResponseDTO(IResponseDTO):
    """Define the shared document response DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.response.document.abstraction import IDocumentResponseDTO
        >>> IDocumentResponseDTO.__name__
        'IDocumentResponseDTO'
    """
