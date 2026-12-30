"""Expose the public interface of tests.utilities.database.

Use this package to group the tests for database utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.database.

Example:
    None.
"""

from tests.utilities.database.abstraction import IDatabaseUtilityTest

__all__ = ["IDatabaseUtilityTest"]
