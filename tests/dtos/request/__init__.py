"""Expose the public interface of tests.dtos.request.

Use this package to group the tests for request dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.request.

Example:
    None.
"""

from tests.dtos.request.abstraction import IRequestDTOTest

__all__ = ["IRequestDTOTest"]
