"""Expose the public interface of tests.constants.

Use this package to group the tests for constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.

Example:
    None.
"""

from tests.constants.abstraction import IConstantTest

__all__ = ["IConstantTest"]
