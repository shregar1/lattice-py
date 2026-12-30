"""Define the common interface for middlewares.response.

Extend IResponseMiddleware when adding implementations to middlewares.response.

Class:
    IResponseMiddleware: Define the shared response middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.response.abstraction import IResponseMiddleware
    >>> IResponseMiddleware.__name__
    'IResponseMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IResponseMiddleware(IMiddleware):
    """Define the shared response middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.response.abstraction import IResponseMiddleware
        >>> IResponseMiddleware.__name__
        'IResponseMiddleware'
    """
