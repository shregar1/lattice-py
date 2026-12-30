"""Expose the public interface of tests.dtos.response.

Use this package to group the tests for response dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.response.

Example:
    None.
"""

from tests.dtos.response.abstraction import IResponseDTOTest

__all__ = ["IResponseDTOTest"]
