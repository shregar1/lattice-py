"""Expose the public interface of exceptions.api.not_found.

Import shared names from exceptions.api.not_found and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.api.not_found.

Example:
    >>> from exceptions.api.not_found import INotFoundException
    >>> INotFoundException is not None
    True
"""

from exceptions.api.not_found.abstraction import INotFoundException

__all__ = ["INotFoundException"]
