"""Expose the public interface of tests.repositories.

Use this package to group the tests for repositories.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.repositories.

Example:
    None.
"""

from tests.repositories.abstraction import IRepositoryTest

__all__ = ["IRepositoryTest"]
