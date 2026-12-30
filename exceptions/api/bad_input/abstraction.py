"""Define the common interface for exceptions.api.bad_input.

Extend IBadInputException when adding implementations to exceptions.api.bad_input.

Class:
    IBadInputException: Define the shared bad input exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.api.bad_input.abstraction import IBadInputException
    >>> IBadInputException.__name__
    'IBadInputException'
"""

from exceptions.api.abstraction import IAPIException


class IBadInputException(IAPIException):
    """Define the shared bad input exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.api.bad_input.abstraction import IBadInputException
        >>> IBadInputException.__name__
        'IBadInputException'
    """
