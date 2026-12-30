"""Define the common interface for dtos.configuration.notification.

Extend INotificationConfigurationDTO when adding implementations to dtos.configuration.notification.

Class:
    INotificationConfigurationDTO: Define the shared notification configuration DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.configuration.notification.abstraction import INotificationConfigurationDTO
    >>> INotificationConfigurationDTO.__name__
    'INotificationConfigurationDTO'
"""

from dtos.configuration.abstraction import IConfigurationDTO


class INotificationConfigurationDTO(IConfigurationDTO):
    """Define the shared notification configuration DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.notification.abstraction import INotificationConfigurationDTO
        >>> INotificationConfigurationDTO.__name__
        'INotificationConfigurationDTO'
    """
