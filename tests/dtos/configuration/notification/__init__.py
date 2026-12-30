"""Expose the public interface of tests.dtos.configuration.notification.

Use this package to group the tests for notification configuration dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.configuration.notification.

Example:
    None.
"""

from tests.dtos.configuration.notification.abstraction import INotificationConfigurationDTOTest

__all__ = ["INotificationConfigurationDTOTest"]
