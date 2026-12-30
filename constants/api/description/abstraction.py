"""Define the common interface for constants.api.description.

Extend IDescriptionAPIConstant when adding implementations to constants.api.description.

Class:
    IDescriptionAPIConstant: Define the shared description API constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.description.abstraction import IDescriptionAPIConstant
    >>> IDescriptionAPIConstant.__name__
    'IDescriptionAPIConstant'
"""

from constants.api.abstraction import IAPIConstant


class IDescriptionAPIConstant(IAPIConstant):
    """Define the shared description API constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.api.description.abstraction import IDescriptionAPIConstant
        >>> IDescriptionAPIConstant.__name__
        'IDescriptionAPIConstant'
    """
