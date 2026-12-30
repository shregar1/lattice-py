"""Expose the public interface of dtos.request.

Import shared names from dtos.request and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.request.
    page.py: Define the shared page request DTO contract.

Example:
    >>> from dtos.request import IRequestDTO
    >>> IRequestDTO is not None
    True
"""

from dtos.request.abstraction import IRequestDTO

__all__ = ["IRequestDTO"]
