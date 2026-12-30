"""Expose the public interface of tests.middlewares.encryption.

Use this package to group the tests for encryption middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.encryption.

Example:
    None.
"""

from tests.middlewares.encryption.abstraction import IEncryptionMiddlewareTest

__all__ = ["IEncryptionMiddlewareTest"]
