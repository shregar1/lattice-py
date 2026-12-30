"""Expose the public interface of tests.constants.config.database.

Use this package to group the tests for database config constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.config.database.

Example:
    None.
"""

from tests.constants.config.database.abstraction import IDatabaseConstantTest

__all__ = ["IDatabaseConstantTest"]
