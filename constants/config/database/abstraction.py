"""Define the common interface for constants.config.database.

Extend IDatabaseConfigurationConstant when adding implementations to constants.config.database.

Class:
    IDatabaseConfigurationConstant: Define the shared database configuration constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.config.database.abstraction import IDatabaseConfigurationConstant
    >>> IDatabaseConfigurationConstant.__name__
    'IDatabaseConfigurationConstant'
"""

from constants.config.abstraction import IConfigurationConstant


class IDatabaseConfigurationConstant(IConfigurationConstant):
    """Define the shared database configuration constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.config.database.abstraction import IDatabaseConfigurationConstant
        >>> IDatabaseConfigurationConstant.__name__
        'IDatabaseConfigurationConstant'
    """
