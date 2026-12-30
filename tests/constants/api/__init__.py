"""Expose the public interface of tests.constants.api.

Use this package to group the tests for constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.api.

Example:
    None.
"""

from tests.constants.api.abstraction import IAPIConstantTest

__all__ = ["IAPIConstantTest"]
