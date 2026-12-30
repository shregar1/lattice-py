"""Define the common interface for exceptions.app.auth.

Extend IAuthException when adding implementations to exceptions.app.auth.

Class:
    IAuthException: Define the shared auth exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.app.auth.abstraction import IAuthException
    >>> IAuthException.__name__
    'IAuthException'
"""

from exceptions.app.abstraction import IAppException


class IAuthException(IAppException):
    """Define the shared auth exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.app.auth.abstraction import IAuthException
        >>> IAuthException.__name__
        'IAuthException'
    """
