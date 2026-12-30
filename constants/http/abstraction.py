"""Define the common interface for constants.http.

Extend IHTTPConstant when adding implementations to constants.http.

Class:
    IHTTPConstant: Define the shared HTTP constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.http.abstraction import IHTTPConstant
    >>> IHTTPConstant.__name__
    'IHTTPConstant'
"""

from constants.abstraction import IConstant


class IHTTPConstant(IConstant):
    """Define the shared HTTP constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.http.abstraction import IHTTPConstant
        >>> IHTTPConstant.__name__
        'IHTTPConstant'
    """
