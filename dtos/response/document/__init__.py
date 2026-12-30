"""Expose the public interface of dtos.response.document.

Import shared names from dtos.response.document and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.response.document.
    upload.py: Represent upload document response data exchanged between layers.

Example:
    >>> from dtos.response.document import IDocumentResponseDTO
    >>> IDocumentResponseDTO is not None
    True
"""

from dtos.response.document.abstraction import IDocumentResponseDTO

__all__ = ["IDocumentResponseDTO"]
