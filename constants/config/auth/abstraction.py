"""Define the common interface for constants.config.auth.

Extend IAuthConfigurationConstant when adding implementations to constants.config.auth.

Class:
    IAuthConfigurationConstant: Define the shared auth configuration constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.config.auth.abstraction import IAuthConfigurationConstant
    >>> IAuthConfigurationConstant.__name__
    'IAuthConfigurationConstant'
"""

from constants.config.abstraction import IConfigurationConstant


class IAuthConfigurationConstant(IConfigurationConstant):
    """Define the shared auth configuration constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.config.auth.abstraction import IAuthConfigurationConstant
        >>> IAuthConfigurationConstant.__name__
        'IAuthConfigurationConstant'
    """
