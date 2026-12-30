"""Expose the public interface of tests.constants.exception.

Use this package to group the tests for exception constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.exception.

Example:
    None.
"""

from tests.constants.exception.abstraction import IExceptionConstantTest

__all__ = ["IExceptionConstantTest"]
