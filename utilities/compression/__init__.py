"""Expose the public interface of utilities.compression.

Import shared names from utilities.compression and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.compression.
    brotli.py: Provide reusable brotli operations.
    gzip.py: Provide reusable gzip operations.
    payload.py: Provide reusable payload compression operations.

Example:
    >>> from utilities.compression import BrotliUtility
    >>> BrotliUtility is not None
    True
"""

from utilities.compression.abstraction import ICompressionUtility
from utilities.compression.brotli import BrotliUtility
from utilities.compression.gzip import GzipUtility
from utilities.compression.payload import PayloadCompressionUtility

__all__ = [
    "BrotliUtility",
    "GzipUtility",
    "ICompressionUtility",
    "PayloadCompressionUtility",
]
