"""Expose the public interface of tests.middlewares.request.

Use this package to group the tests for request middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.request.

Example:
    None.
"""

from tests.middlewares.request.abstraction import IRequestMiddlewareTest

__all__ = ["IRequestMiddlewareTest"]
