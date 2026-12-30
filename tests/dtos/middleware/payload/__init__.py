"""Expose the public interface of tests.dtos.middleware.payload.

Use this package to group the tests for payload middleware dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.middleware.payload.

Example:
    None.
"""

from tests.dtos.middleware.payload.abstraction import IPayloadMiddlewareDTOTest

__all__ = ["IPayloadMiddlewareDTOTest"]
