"""Expose the public interface of dtos.configuration.notification.

Import shared names from dtos.configuration.notification and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.configuration.notification.

Example:
    >>> from dtos.configuration.notification import INotificationConfigurationDTO
    >>> INotificationConfigurationDTO is not None
    True
"""

from dtos.configuration.notification.abstraction import INotificationConfigurationDTO

__all__ = ["INotificationConfigurationDTO"]
