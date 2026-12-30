"""Define the common interface for dtos.response.

Extend IResponseDTO when adding implementations to dtos.response.

Class:
    IResponseDTO: Define the shared response DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.response.abstraction import IResponseDTO
    >>> IResponseDTO.__name__
    'IResponseDTO'
"""

from dtos.abstraction import IDTO


class IResponseDTO(IDTO):
    """Define the shared response DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.response.abstraction import IResponseDTO
        >>> IResponseDTO.__name__
        'IResponseDTO'
    """
