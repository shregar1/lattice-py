"""Expose the public interface of tests.constants.middleware.

Use this package to group the tests for middleware constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.middleware.

Example:
    None.
"""

from tests.constants.middleware.abstraction import IMiddlewareConstantTest

__all__ = ["IMiddlewareConstantTest"]
