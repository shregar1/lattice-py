"""Expose the public interface of models.lookup.

Import shared names from models.lookup and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for models.lookup.

Example:
    >>> from models.lookup import ILookupModel
    >>> ILookupModel is not None
    True
"""

from models.lookup.abstraction import ILookupModel

__all__ = ["ILookupModel"]
