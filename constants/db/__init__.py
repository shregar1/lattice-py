"""Expose the public interface of constants.db.

Import shared names from constants.db and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.db.
    limit.py: Define the supported values for DB limit.

Example:
    >>> from constants.db import DBLimit
    >>> DBLimit is not None
    True
"""

from constants.db.abstraction import IDBConstant
from constants.db.limit import DBLimit

__all__ = ["DBLimit", "IDBConstant"]
