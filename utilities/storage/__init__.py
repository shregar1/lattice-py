"""Expose the public interface of utilities.storage.

Import shared names from utilities.storage and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.storage.
    s3.py: Define s3 storage utilities types.

Example:
    >>> from utilities.storage import S3StorageUtility
    >>> S3StorageUtility is not None
    True
"""

from utilities.storage.abstraction import IStorageUtility
from utilities.storage.s3 import S3StorageUtility, StorageListingError

__all__ = [
    "IStorageUtility",
    "S3StorageUtility",
    "StorageListingError",
]
