"""Expose the public interface of tests.exceptions.api.bad_input.

Use this package to group the tests for bad input exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.api.bad_input.

Example:
    None.
"""

from tests.exceptions.api.bad_input.abstraction import IBadInputExceptionTest

__all__ = ["IBadInputExceptionTest"]
