"""Expose the public interface of configurations.notification.

Import shared names from configurations.notification and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for configurations.notification.

Example:
    >>> from configurations.notification import INotificationConfiguration
    >>> INotificationConfiguration is not None
    True
"""

from configurations.notification.abstraction import INotificationConfiguration

__all__ = ["INotificationConfiguration"]
