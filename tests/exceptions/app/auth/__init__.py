"""Expose the public interface of tests.exceptions.app.auth.

Use this package to group the tests for auth app exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.app.auth.

Example:
    None.
"""

from tests.exceptions.app.auth.abstraction import IAuthExceptionTest

__all__ = ["IAuthExceptionTest"]
