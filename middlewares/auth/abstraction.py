"""Define the common interface for middlewares.auth.

Extend IAuthMiddleware when adding implementations to middlewares.auth.

Class:
    IAuthMiddleware: Define the shared auth middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.auth.abstraction import IAuthMiddleware
    >>> IAuthMiddleware.__name__
    'IAuthMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IAuthMiddleware(IMiddleware):
    """Define the shared auth middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.auth.abstraction import IAuthMiddleware
        >>> IAuthMiddleware.__name__
        'IAuthMiddleware'
    """
