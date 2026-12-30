"""Expose the public interface of tests.repositories.lookup.

Use this package to group the tests for lookup repositories.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.repositories.lookup.

Example:
    None.
"""

from tests.repositories.lookup.abstraction import ILookupRepositoryTest

__all__ = ["ILookupRepositoryTest"]
