"""Expose the public interface of constants.lookup.

Import shared names from constants.lookup and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.lookup.
    user_type.py: Define the supported values for user type.

Example:
    >>> from constants.lookup import ILookupConstant
    >>> ILookupConstant is not None
    True
"""

from constants.lookup.abstraction import ILookupConstant

__all__ = ["ILookupConstant"]
