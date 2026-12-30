"""Define the common interface for exceptions.

Extend IException when adding implementations to exceptions.

Class:
    IException: Define the shared exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.abstraction import IException
    >>> IException.__name__
    'IException'
"""

from abstractions.exception import ExceptionLayer


class IException(ExceptionLayer):
    """Define the shared exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.abstraction import IException
        >>> IException.__name__
        'IException'
    """
