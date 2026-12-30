"""Expose the public interface of tests.middlewares.validation.

Use this package to group the tests for validation middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.validation.

Example:
    None.
"""

from tests.middlewares.validation.abstraction import IValidationMiddlewareTest

__all__ = ["IValidationMiddlewareTest"]
