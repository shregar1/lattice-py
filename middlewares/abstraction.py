"""Define the common interface for middlewares.

Extend IMiddleware when adding implementations to middlewares.

Class:
    IMiddleware: Define the shared middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.abstraction import IMiddleware
    >>> IMiddleware.__name__
    'IMiddleware'
"""

from abstractions.middleware import MiddlewareLayer


class IMiddleware(MiddlewareLayer):
    """Define the shared middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.abstraction import IMiddleware
        >>> IMiddleware.__name__
        'IMiddleware'
    """
