"""Define the common interface for constants.lookup.

Extend ILookupConstant when adding implementations to constants.lookup.

Class:
    ILookupConstant: Define the shared lookup constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.lookup.abstraction import ILookupConstant
    >>> ILookupConstant.__name__
    'ILookupConstant'
"""

from constants.abstraction import IConstant


class ILookupConstant(IConstant):
    """Define the shared lookup constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.lookup.abstraction import ILookupConstant
        >>> ILookupConstant.__name__
        'ILookupConstant'
    """
