"""Define the common interface for exceptions.api.

Extend IAPIException when adding implementations to exceptions.api.

Class:
    IAPIException: Define the shared API exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.api.abstraction import IAPIException
    >>> IAPIException.__name__
    'IAPIException'
"""

from exceptions.abstraction import IException


class IAPIException(IException):
    """Define the shared API exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.api.abstraction import IAPIException
        >>> IAPIException.__name__
        'IAPIException'
    """
