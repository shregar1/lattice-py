"""Expose the public interface of services.repository.

Import shared names from services.repository and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for services.repository.

Example:
    >>> from services.repository import IRepositoryService
    >>> IRepositoryService is not None
    True
"""

from services.repository.abstraction import IRepositoryService

__all__ = ["IRepositoryService"]
