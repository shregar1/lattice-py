"""Expose the public interface of tests.configurations.notification.

Use this package to group the tests for notification configurations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.configurations.notification.

Example:
    None.
"""

from tests.configurations.notification.abstraction import INotificationConfigurationTest

__all__ = ["INotificationConfigurationTest"]
