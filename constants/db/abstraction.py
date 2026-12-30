"""Define the common interface for constants.db.

Extend IDBConstant when adding implementations to constants.db.

Class:
    IDBConstant: Define the shared DB constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.db.abstraction import IDBConstant
    >>> IDBConstant.__name__
    'IDBConstant'
"""

from constants.abstraction import IConstant


class IDBConstant(IConstant):
    """Define the shared DB constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.db.abstraction import IDBConstant
        >>> IDBConstant.__name__
        'IDBConstant'
    """
