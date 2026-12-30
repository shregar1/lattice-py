"""Expose the public interface of exceptions.api.security.

Import shared names from exceptions.api.security and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.api.security.

Example:
    >>> from exceptions.api.security import ISecurityException
    >>> ISecurityException is not None
    True
"""

from exceptions.api.security.abstraction import ISecurityException

__all__ = ["ISecurityException"]
