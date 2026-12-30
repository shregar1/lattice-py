"""Expose the public interface of tests.dtos.middleware.

Use this package to group the tests for middleware dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.middleware.

Example:
    None.
"""

from tests.dtos.middleware.abstraction import IMiddlewareDTOTest

__all__ = ["IMiddlewareDTOTest"]
