"""Expose the public interface of constants.config.notification.

Import shared names from constants.config.notification and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.config.notification.

Example:
    >>> from constants.config.notification import INotificationConfigurationConstant
    >>> INotificationConfigurationConstant is not None
    True
"""

from constants.config.notification.abstraction import INotificationConfigurationConstant

__all__ = ["INotificationConfigurationConstant"]
