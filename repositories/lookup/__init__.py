"""Expose the public interface of repositories.lookup.

Import shared names from repositories.lookup and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for repositories.lookup.

Example:
    >>> from repositories.lookup import ILookupRepository
    >>> ILookupRepository is not None
    True
"""

from repositories.lookup.abstraction import ILookupRepository

__all__ = ["ILookupRepository"]
