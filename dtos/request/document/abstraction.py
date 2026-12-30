"""Define the common interface for dtos.request.document.

Extend IDocumentRequestDTO when adding implementations to dtos.request.document.

Class:
    IDocumentRequestDTO: Define the shared document request DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.request.document.abstraction import IDocumentRequestDTO
    >>> IDocumentRequestDTO.__name__
    'IDocumentRequestDTO'
"""

from dtos.request.abstraction import IRequestDTO


class IDocumentRequestDTO(IRequestDTO):
    """Define the shared document request DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.request.document.abstraction import IDocumentRequestDTO
        >>> IDocumentRequestDTO.__name__
        'IDocumentRequestDTO'
    """
