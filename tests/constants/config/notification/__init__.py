"""Expose the public interface of tests.constants.config.notification.

Use this package to group the tests for notification config constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.config.notification.

Example:
    None.
"""

from tests.constants.config.notification.abstraction import INotificationConstantTest

__all__ = ["INotificationConstantTest"]
