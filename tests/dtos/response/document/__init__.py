"""Expose the public interface of tests.dtos.response.document.

Use this package to group the tests for document response dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.response.document.

Example:
    None.
"""

from tests.dtos.response.document.abstraction import IDocumentResponseDTOTest

__all__ = ["IDocumentResponseDTOTest"]
