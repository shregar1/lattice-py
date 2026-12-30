"""Define the common interface for exceptions.app.

Extend IAppException when adding implementations to exceptions.app.

Class:
    IAppException: Define the shared app exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.app.abstraction import IAppException
    >>> IAppException.__name__
    'IAppException'
"""

from exceptions.abstraction import IException


class IAppException(IException):
    """Define the shared app exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.app.abstraction import IAppException
        >>> IAppException.__name__
        'IAppException'
    """
