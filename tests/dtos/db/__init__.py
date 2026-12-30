"""Expose the public interface of tests.dtos.db.

Use this package to group the tests for db dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.db.

Example:
    None.
"""

from tests.dtos.db.abstraction import IDBDTOTest

__all__ = ["IDBDTOTest"]
