"""Expose the public interface of tests.middlewares.

Use this package to group the tests for middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.
    test_compression.py: Verify content coding negotiation.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest

__all__ = ["IMiddlewareTest"]
