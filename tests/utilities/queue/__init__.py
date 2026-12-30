"""Expose the public interface of tests.utilities.queue.

Use this package to group the tests for queue utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.queue.

Example:
    None.
"""

from tests.utilities.queue.abstraction import IQueueUtilityTest

__all__ = ["IQueueUtilityTest"]
