"""Expose the public interface of tests.constants.db.

Use this package to group the tests for db constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.db.

Example:
    None.
"""

from tests.constants.db.abstraction import IDBConstantTest

__all__ = ["IDBConstantTest"]
