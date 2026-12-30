"""Expose the public interface of utilities.crypto.

Import shared names from utilities.crypto and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.crypto.
    crypto.py: Provide reusable crypto operations.
    ecdh.py: Provide reusable ECDH operations.
    fernet.py: Provide reusable fernet crypto operations.

Example:
    >>> from utilities.crypto import CryptoUtility
    >>> CryptoUtility is not None
    True
"""

from utilities.crypto.abstraction import ICryptoUtility
from utilities.crypto.crypto import CryptoUtility

__all__ = ["CryptoUtility", "ICryptoUtility"]
