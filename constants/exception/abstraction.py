"""Define the common interface for constants.exception.

Extend IExceptionConstant when adding implementations to constants.exception.

Class:
    IExceptionConstant: Define the shared exception constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.exception.abstraction import IExceptionConstant
    >>> IExceptionConstant.__name__
    'IExceptionConstant'
"""

from constants.abstraction import IConstant


class IExceptionConstant(IConstant):
    """Define the shared exception constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.exception.abstraction import IExceptionConstant
        >>> IExceptionConstant.__name__
        'IExceptionConstant'
    """
