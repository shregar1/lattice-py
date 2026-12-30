"""Expose the public interface of tests.exceptions.

Use this package to group the tests for exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.

Example:
    None.
"""

from tests.exceptions.abstraction import IExceptionTest

__all__ = ["IExceptionTest"]
