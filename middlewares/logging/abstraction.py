"""Define the common interface for middlewares.logging.

Extend ILoggingMiddleware when adding implementations to middlewares.logging.

Class:
    ILoggingMiddleware: Define the shared logging middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.logging.abstraction import ILoggingMiddleware
    >>> ILoggingMiddleware.__name__
    'ILoggingMiddleware'
"""

from middlewares.abstraction import IMiddleware


class ILoggingMiddleware(IMiddleware):
    """Define the shared logging middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.logging.abstraction import ILoggingMiddleware
        >>> ILoggingMiddleware.__name__
        'ILoggingMiddleware'
    """
