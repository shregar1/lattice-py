"""Expose the public interface of tests.utilities.storage.

Use this package to group the tests for storage utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.storage.

Example:
    None.
"""

from tests.utilities.storage.abstraction import IStorageUtilityTest

__all__ = ["IStorageUtilityTest"]
