"""Expose the public interface of dtos.db.

Import shared names from dtos.db and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.db.

Example:
    >>> from dtos.db import IDBDTO
    >>> IDBDTO is not None
    True
"""

from dtos.db.abstraction import IDBDTO

__all__ = ["IDBDTO"]
