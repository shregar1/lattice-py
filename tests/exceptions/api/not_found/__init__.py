"""Expose the public interface of tests.exceptions.api.not_found.

Use this package to group the tests for not found exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.api.not_found.

Example:
    None.
"""

from tests.exceptions.api.not_found.abstraction import INotFoundExceptionTest

__all__ = ["INotFoundExceptionTest"]
