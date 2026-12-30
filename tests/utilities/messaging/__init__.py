"""Expose the public interface of tests.utilities.messaging.

Use this package to group the tests for messaging utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.messaging.

Example:
    None.
"""

from tests.utilities.messaging.abstraction import IMessagingUtilityTest

__all__ = ["IMessagingUtilityTest"]
