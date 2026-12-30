"""Define the common interface for constants.config.

Extend IConfigurationConstant when adding implementations to constants.config.

Class:
    IConfigurationConstant: Define the shared configuration constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.config.abstraction import IConfigurationConstant
    >>> IConfigurationConstant.__name__
    'IConfigurationConstant'
"""

from constants.abstraction import IConstant


class IConfigurationConstant(IConstant):
    """Define the shared configuration constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.config.abstraction import IConfigurationConstant
        >>> IConfigurationConstant.__name__
        'IConfigurationConstant'
    """
