"""Expose the public interface of tests.configurations.database.

Use this package to group the tests for database configurations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.configurations.database.

Example:
    None.
"""

from tests.configurations.database.abstraction import IDatabaseConfigurationTest

__all__ = ["IDatabaseConfigurationTest"]
