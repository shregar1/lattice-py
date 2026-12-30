"""Define the common interface for constants.middleware.

Extend IMiddlewareConstant when adding implementations to constants.middleware.

Class:
    IMiddlewareConstant: Define the shared middleware constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.abstraction import IMiddlewareConstant
    >>> IMiddlewareConstant.__name__
    'IMiddlewareConstant'
"""

from constants.abstraction import IConstant


class IMiddlewareConstant(IConstant):
    """Define the shared middleware constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.middleware.abstraction import IMiddlewareConstant
        >>> IMiddlewareConstant.__name__
        'IMiddlewareConstant'
    """
