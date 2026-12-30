"""Expose the public interface of tests.factories.

Use this package to group the tests for factories.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.factories.

Example:
    None.
"""

from tests.factories.abstraction import IFactoryTest

__all__ = ["IFactoryTest"]
