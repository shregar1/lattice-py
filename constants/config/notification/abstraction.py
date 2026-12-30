"""Define the common interface for constants.config.notification.

Extend INotificationConfigurationConstant when adding implementations to constants.config.notification.

Class:
    INotificationConfigurationConstant: Define the shared notification configuration constant contract.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.config.notification.abstraction import INotificationConfigurationConstant
    >>> INotificationConfigurationConstant.__name__
    'INotificationConfigurationConstant'
"""

from constants.config.abstraction import IConfigurationConstant


class INotificationConfigurationConstant(IConfigurationConstant):
    """Define the shared notification configuration constant contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from constants.config.notification.abstraction import INotificationConfigurationConstant
        >>> INotificationConfigurationConstant.__name__
        'INotificationConfigurationConstant'
    """
