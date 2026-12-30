"""Expose the public interface of tests.models.lookup.

Use this package to group the tests for lookup models.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.models.lookup.

Example:
    None.
"""

from tests.models.lookup.abstraction import ILookupModelTest

__all__ = ["ILookupModelTest"]
