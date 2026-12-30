"""Define the common interface for dtos.middleware.

Extend IMiddlewareDTO when adding implementations to dtos.middleware.

Class:
    IMiddlewareDTO: Define the shared middleware DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.abstraction import IMiddlewareDTO
    >>> IMiddlewareDTO.__name__
    'IMiddlewareDTO'
"""

from dtos.abstraction import IDTO


class IMiddlewareDTO(IDTO):
    """Define the shared middleware DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.abstraction import IMiddlewareDTO
        >>> IMiddlewareDTO.__name__
        'IMiddlewareDTO'
    """
