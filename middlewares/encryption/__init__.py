"""Expose the public interface of middlewares.encryption.

Import shared names from middlewares.encryption and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for middlewares.encryption.
    ecdh.py: Apply ECDH decryption policy to the request lifecycle.

Example:
    >>> from middlewares.encryption import ECDHDecryptionMiddleware
    >>> ECDHDecryptionMiddleware is not None
    True
"""

from middlewares.encryption.abstraction import IEncryptionMiddleware
from middlewares.encryption.ecdh import ECDHDecryptionMiddleware

__all__ = [
    "ECDHDecryptionMiddleware",
    "IEncryptionMiddleware",
]
