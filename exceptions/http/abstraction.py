"""Define the common interface for exceptions.http.

Extend IHTTPException when adding implementations to exceptions.http.

Class:
    IHTTPException: Define the shared HTTP exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.http.abstraction import IHTTPException
    >>> IHTTPException.__name__
    'IHTTPException'
"""

from exceptions.abstraction import IException


class IHTTPException(IException):
    """Define the shared HTTP exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.http.abstraction import IHTTPException
        >>> IHTTPException.__name__
        'IHTTPException'
    """
