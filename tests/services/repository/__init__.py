"""Expose the public interface of tests.services.repository.

Use this package to group the tests for repository services.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.services.repository.

Example:
    None.
"""

from tests.services.repository.abstraction import IRepositoryServiceTest

__all__ = ["IRepositoryServiceTest"]
