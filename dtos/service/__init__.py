"""Expose the public interface of dtos.service.

Import shared names from dtos.service and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.service.

Example:
    >>> from dtos.service import IServiceDTO
    >>> IServiceDTO is not None
    True
"""

from dtos.service.abstraction import IServiceDTO

__all__ = ["IServiceDTO"]
