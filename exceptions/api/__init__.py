"""Expose the public interface of exceptions.api.

Import shared names from exceptions.api and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.api.

Example:
    >>> from exceptions.api import IAPIException
    >>> IAPIException is not None
    True
"""

from exceptions.api.abstraction import IAPIException

__all__ = ["IAPIException"]
