"""Define the common interface for dtos.service.

Extend IServiceDTO when adding implementations to dtos.service.

Class:
    IServiceDTO: Define the shared service DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.service.abstraction import IServiceDTO
    >>> IServiceDTO.__name__
    'IServiceDTO'
"""

from dtos.abstraction import IDTO


class IServiceDTO(IDTO):
    """Define the shared service DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.service.abstraction import IServiceDTO
        >>> IServiceDTO.__name__
        'IServiceDTO'
    """
