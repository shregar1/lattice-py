"""Define the common interface for middlewares.request.

Extend IRequestMiddleware when adding implementations to middlewares.request.

Class:
    IRequestMiddleware: Define the shared request middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.request.abstraction import IRequestMiddleware
    >>> IRequestMiddleware.__name__
    'IRequestMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IRequestMiddleware(IMiddleware):
    """Define the shared request middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.request.abstraction import IRequestMiddleware
        >>> IRequestMiddleware.__name__
        'IRequestMiddleware'
    """
