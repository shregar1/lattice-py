"""Define the common interface for exceptions.api.security.

Extend ISecurityException when adding implementations to exceptions.api.security.

Class:
    ISecurityException: Define the shared security exception contract.

Method:
    None.

Var:
    None.

Example:
    >>> from exceptions.api.security.abstraction import ISecurityException
    >>> ISecurityException.__name__
    'ISecurityException'
"""

from exceptions.api.abstraction import IAPIException


class ISecurityException(IAPIException):
    """Define the shared security exception contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from exceptions.api.security.abstraction import ISecurityException
        >>> ISecurityException.__name__
        'ISecurityException'
    """
