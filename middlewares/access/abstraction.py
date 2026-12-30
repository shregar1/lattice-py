"""Define the common interface for middlewares.access.

Extend IAccessMiddleware when adding implementations to middlewares.access.

Class:
    IAccessMiddleware: Define the shared access middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.access.abstraction import IAccessMiddleware
    >>> IAccessMiddleware.__name__
    'IAccessMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IAccessMiddleware(IMiddleware):
    """Define the shared access middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.access.abstraction import IAccessMiddleware
        >>> IAccessMiddleware.__name__
        'IAccessMiddleware'
    """
