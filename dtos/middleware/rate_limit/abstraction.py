"""Define the common interface for dtos.middleware.rate_limit.

Extend IRateLimitMiddlewareDTO when adding implementations to dtos.middleware.rate_limit.

Class:
    IRateLimitMiddlewareDTO: Define the shared rate limit middleware DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
    >>> IRateLimitMiddlewareDTO.__name__
    'IRateLimitMiddlewareDTO'
"""

from dtos.middleware.abstraction import IMiddlewareDTO


class IRateLimitMiddlewareDTO(IMiddlewareDTO):
    """Define the shared rate limit middleware DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
        >>> IRateLimitMiddlewareDTO.__name__
        'IRateLimitMiddlewareDTO'
    """
