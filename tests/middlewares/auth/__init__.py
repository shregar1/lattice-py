"""Expose the public interface of tests.middlewares.auth.

Use this package to group the tests for auth middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.auth.

Example:
    None.
"""

from tests.middlewares.auth.abstraction import IAuthMiddlewareTest

__all__ = ["IAuthMiddlewareTest"]
