"""Define the common interface for constants.layer.

Extend ILayerConstant when adding implementations to constants.layer.

Class:
    ILayerConstant: Define the shared layer constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.abstraction import ILayerConstant
    >>> ILayerConstant.__name__
    'ILayerConstant'
"""

from constants.abstraction import IConstant


class ILayerConstant(IConstant):
    """Define the shared layer constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.layer.abstraction import ILayerConstant
        >>> ILayerConstant.__name__
        'ILayerConstant'
    """
