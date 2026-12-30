"""Define the common interface for constants.

Extend IConstant when adding implementations to constants.

Class:
    IConstant: Define the shared constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.abstraction import IConstant
    >>> IConstant.__name__
    'IConstant'
"""

from abstractions.constant import ConstantLayer


class IConstant(ConstantLayer):
    """Define the shared constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.abstraction import IConstant
        >>> IConstant.__name__
        'IConstant'
    """
