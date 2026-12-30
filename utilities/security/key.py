"""Provide reusable key operations.

Import KeyUtility from utilities.security.key.

Class:
    KeyUtility: Provide reusable key operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.key import KeyUtility
    >>> hasattr(KeyUtility, "KEY_BYTES")
    True
"""

import hashlib
import hmac
import secrets
from typing import Final

from utilities.security.abstraction import ISecurityUtility


# A key is random and long, so a plain SHA-256 is enough to store it safely.
class KeyUtility(ISecurityUtility):
    """Provide reusable key operations.

    Attributes:
        KEY_BYTES (Final[int]): Named value for key bytes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate(length=...) (str): Generate key utility.
        hash(key) (str): Return hash for KeyUtility.
        matches(key, key_hash) (bool): Return matches for KeyUtility.

    Example:
        >>> from utilities.security.key import KeyUtility
        >>> hasattr(KeyUtility, "KEY_BYTES")
        True
    """

    KEY_BYTES: Final[int] = 32

    def generate(self, length: int = KEY_BYTES) -> str:
        """Generate key utility.

        Args:
            length (int): Length.

        Returns:
            str: Generate result for KeyUtility.

        Raises:
            None.
        """
        return secrets.token_urlsafe(length)

    def hash(self, key: str) -> str:
        """Return hash for KeyUtility.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            str: Hash result for KeyUtility.

        Raises:
            None.
        """
        return hashlib.sha256(key.encode()).hexdigest()

    def matches(self, key: str, key_hash: str) -> bool:
        """Return matches for KeyUtility.

        Args:
            key (str): Lookup key for the requested entry.
            key_hash (str): Key hash.

        Returns:
            bool: Whether the matches check succeeds.

        Raises:
            None.
        """
        return hmac.compare_digest(self.hash(key), key_hash)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "KeyUtility"
