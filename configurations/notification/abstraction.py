"""Define the common interface for configurations.notification.

Extend INotificationConfiguration when adding implementations to configurations.notification.

Class:
    INotificationConfiguration: Define the shared notification configuration contract.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.notification.abstraction import INotificationConfiguration
    >>> INotificationConfiguration.__name__
    'INotificationConfiguration'
"""

from configurations.abstraction import IStoredConfiguration


class INotificationConfiguration(IStoredConfiguration):
    """Define the shared notification configuration contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from configurations.notification.abstraction import INotificationConfiguration
        >>> INotificationConfiguration.__name__
        'INotificationConfiguration'
    """
