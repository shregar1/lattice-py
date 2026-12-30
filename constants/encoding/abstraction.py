"""Define the common interface for constants.encoding.

Extend IEncodingConstant when adding implementations to constants.encoding.

Class:
    IEncodingConstant: Define the shared encoding constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.encoding.abstraction import IEncodingConstant
    >>> IEncodingConstant.__name__
    'IEncodingConstant'
"""

from constants.abstraction import IConstant


class IEncodingConstant(IConstant):
    """Define the shared encoding constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.encoding.abstraction import IEncodingConstant
        >>> IEncodingConstant.__name__
        'IEncodingConstant'
    """
