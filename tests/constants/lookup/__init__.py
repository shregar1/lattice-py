"""Expose the public interface of tests.constants.lookup.

Use this package to group the tests for lookup constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.lookup.

Example:
    None.
"""

from tests.constants.lookup.abstraction import ILookupConstantTest

__all__ = ["ILookupConstantTest"]
