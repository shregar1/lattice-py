"""Expose the public interface of tests.dtos.configuration.database.

Use this package to group the tests for database configuration dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.configuration.database.

Example:
    None.
"""

from tests.dtos.configuration.database.abstraction import IDatabaseConfigurationDTOTest

__all__ = ["IDatabaseConfigurationDTOTest"]
