"""Define the common interface for dtos.middleware.payload.

Extend IPayloadMiddlewareDTO when adding implementations to dtos.middleware.payload.

Class:
    IPayloadMiddlewareDTO: Define the shared payload middleware DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.payload.abstraction import IPayloadMiddlewareDTO
    >>> IPayloadMiddlewareDTO.__name__
    'IPayloadMiddlewareDTO'
"""

from dtos.middleware.abstraction import IMiddlewareDTO


class IPayloadMiddlewareDTO(IMiddlewareDTO):
    """Define the shared payload middleware DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.payload.abstraction import IPayloadMiddlewareDTO
        >>> IPayloadMiddlewareDTO.__name__
        'IPayloadMiddlewareDTO'
    """
