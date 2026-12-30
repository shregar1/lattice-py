"""Expose the public interface of tests.exceptions.api.

Use this package to group the tests for exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.api.

Example:
    None.
"""

from tests.exceptions.api.abstraction import IAPIExceptionTest

__all__ = ["IAPIExceptionTest"]
