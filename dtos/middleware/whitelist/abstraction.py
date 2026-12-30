"""Define the common interface for dtos.middleware.whitelist.

Extend IWhitelistMiddlewareDTO when adding implementations to dtos.middleware.whitelist.

Class:
    IWhitelistMiddlewareDTO: Define the shared whitelist middleware DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.whitelist.abstraction import IWhitelistMiddlewareDTO
    >>> IWhitelistMiddlewareDTO.__name__
    'IWhitelistMiddlewareDTO'
"""

from dtos.middleware.abstraction import IMiddlewareDTO


class IWhitelistMiddlewareDTO(IMiddlewareDTO):
    """Define the shared whitelist middleware DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.whitelist.abstraction import IWhitelistMiddlewareDTO
        >>> IWhitelistMiddlewareDTO.__name__
        'IWhitelistMiddlewareDTO'
    """
