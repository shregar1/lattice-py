"""Provide reusable crypto operations.

Import CryptoUtility from utilities.crypto.crypto.

Class:
    CryptoUtility: Provide reusable crypto operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.crypto.crypto import CryptoUtility
    >>> from inspect import signature
    >>> 'data' in signature(CryptoUtility.sha256).parameters
    True
"""

import hashlib
import secrets

from utilities.crypto.abstraction import ICryptoUtility


class CryptoUtility(ICryptoUtility):
    """Provide reusable crypto operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        sha256(data) (str): Return sha256 for CryptoUtility.
        random_token(length=32) (str): Return random token for CryptoUtility.
        random_bytes(length=32) (bytes): Return random bytes for CryptoUtility.
        random_hex(length=16) (str): Return random hex for CryptoUtility.

    Example:
        >>> from utilities.crypto.crypto import CryptoUtility
        >>> from inspect import signature
        >>> 'data' in signature(CryptoUtility.sha256).parameters
        True
    """

    def sha256(self, data: bytes | str) -> str:
        """Return sha256 for CryptoUtility.

        Args:
            data (bytes | str): Input data for this operation.

        Returns:
            str: Sha256 result for CryptoUtility.

        Raises:
            None.
        """
        return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()

    def random_token(self, length: int = 32) -> str:
        """Return random token for CryptoUtility.

        Args:
            length (int): Length.

        Returns:
            str: Random token result for CryptoUtility.

        Raises:
            None.
        """
        return secrets.token_urlsafe(length)

    def random_bytes(self, length: int = 32) -> bytes:
        """Return random bytes for CryptoUtility.

        Args:
            length (int): Length.

        Returns:
            bytes: Random bytes result for CryptoUtility.

        Raises:
            None.
        """
        return secrets.token_bytes(length)

    def random_hex(self, length: int = 16) -> str:
        """Return random hex for CryptoUtility.

        Args:
            length (int): Length.

        Returns:
            str: Random hex result for CryptoUtility.

        Raises:
            None.
        """
        return secrets.token_hex(length)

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
        return type(self).__name__
