"""Define the common interface for constants.api.definition.

Extend IDefinitionAPIConstant when adding implementations to constants.api.definition.

Class:
    IDefinitionAPIConstant: Define the shared definition API constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.definition.abstraction import IDefinitionAPIConstant
    >>> IDefinitionAPIConstant.__name__
    'IDefinitionAPIConstant'
"""

from constants.api.abstraction import IAPIConstant


class IDefinitionAPIConstant(IAPIConstant):
    """Define the shared definition API constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.api.definition.abstraction import IDefinitionAPIConstant
        >>> IDefinitionAPIConstant.__name__
        'IDefinitionAPIConstant'
    """
