"""Define the common interface for exceptions.api.not_found.

Extend INotFoundException when adding implementations to exceptions.api.not_found.

Class:
    INotFoundException: Define the shared not found exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.api.not_found.abstraction import INotFoundException
    >>> INotFoundException.__name__
    'INotFoundException'
"""

from exceptions.api.abstraction import IAPIException


class INotFoundException(IAPIException):
    """Define the shared not found exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.api.not_found.abstraction import INotFoundException
        >>> INotFoundException.__name__
        'INotFoundException'
    """
