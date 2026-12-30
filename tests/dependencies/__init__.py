"""Expose the public interface of tests.dependencies.

Use this package to group the tests for dependencies.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dependencies.

Example:
    None.
"""

from tests.dependencies.abstraction import IDependencyTest

__all__ = ["IDependencyTest"]
