"""Expose the public interface of dtos.

Import shared names from dtos and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.

Example:
    >>> from dtos import IDTO
    >>> IDTO is not None
    True
"""

from dtos.abstraction import IDTO

__all__ = ["IDTO"]
