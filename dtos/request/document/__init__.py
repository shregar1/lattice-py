"""Expose the public interface of dtos.request.document.

Import shared names from dtos.request.document and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.request.document.
    metadata.py: Represent metadata request data exchanged between layers.
    upload.py: Represent upload document request data exchanged between layers.

Example:
    >>> from dtos.request.document import MetadataRequestDTO
    >>> MetadataRequestDTO is not None
    True
"""

from dtos.request.document.abstraction import IDocumentRequestDTO
from dtos.request.document.metadata import MetadataRequestDTO

__all__ = ["IDocumentRequestDTO", "MetadataRequestDTO"]
