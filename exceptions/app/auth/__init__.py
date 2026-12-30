"""Expose the public interface of exceptions.app.auth.

Import shared names from exceptions.app.auth and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.app.auth.

Example:
    >>> from exceptions.app.auth import IAuthException
    >>> IAuthException is not None
    True
"""

from exceptions.app.auth.abstraction import IAuthException

__all__ = ["IAuthException"]
