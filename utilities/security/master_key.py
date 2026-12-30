"""Provide reusable master key operations.

Import MasterKeyUtility from utilities.security.master_key.

Class:
    MasterKeyUtility: Provide reusable master key operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.master_key import MasterKeyUtility
    >>> hasattr(MasterKeyUtility, "MAGIC_HEADER")
    True
"""

import os
from typing import Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from utilities.env import first_env
from utilities.security.abstraction import ISecurityUtility


class MasterKeyUtility(ISecurityUtility):
    """Provide reusable master key operations.

    Attributes:
        MAGIC_HEADER (bytes): Named value for magic header.
        NONCE_LENGTH (int): Named value for nonce length.
        KEY_LENGTH (int): Named value for key length.
        entity (str): Name used to identify the component within its layer.

    Methods:
        derive_key(owner) (bytes): Derive key.
        encrypt(data, owner) (bytes): Encrypt master key utility.
        decrypt(blob, owner) (bytes): Decrypt master key utility.

    Example:
        >>> from utilities.security.master_key import MasterKeyUtility
        >>> hasattr(MasterKeyUtility, "MAGIC_HEADER")
        True
    """

    MAGIC_HEADER: bytes = b"MK01"
    NONCE_LENGTH: int = 12
    KEY_LENGTH: int = 32

    def __init__(
        self, master_secret: str | None = None, salt: str | None = None, *args: Any, **kwargs: Any
    ) -> None:
        """Initialize MasterKeyUtility.

        Args:
            master_secret (str | None): Master secret.
            salt (str | None): Salt.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            RuntimeError: Set MASTER_KEY_SECRET and MASTER_KEY_SALT.
        """
        super().__init__(*args, **kwargs)
        master_secret = master_secret or first_env("MASTER_KEY_SECRET")
        salt = salt or first_env("MASTER_KEY_SALT")
        if not master_secret or not salt:
            raise RuntimeError("Set MASTER_KEY_SECRET and MASTER_KEY_SALT")
        self._master_secret = master_secret.encode()
        self._salt = salt.encode()

    def derive_key(self, owner: str) -> bytes:
        """Derive key.

        Args:
            owner (str): Principal or squad responsible for this resource.

        Returns:
            bytes: Derive key result for MasterKeyUtility.

        Raises:
            ValueError: Owner is required to derive a key.
        """
        if not owner:
            raise ValueError("owner is required to derive a key")
        return HKDF(
            algorithm=hashes.SHA256(), length=self.KEY_LENGTH, salt=self._salt, info=f"owner:{owner}".encode()
        ).derive(self._master_secret)

    def encrypt(self, data: bytes, owner: str) -> bytes:
        """Encrypt master key utility.

        Args:
            data (bytes): Input data for this operation.
            owner (str): Principal or squad responsible for this resource.

        Returns:
            bytes: Encrypt result for MasterKeyUtility.

        Raises:
            None.
        """
        nonce = os.urandom(self.NONCE_LENGTH)
        # The owner is authenticated too, so one owner's blob cannot be replayed as another's.
        return self.MAGIC_HEADER + nonce + AESGCM(self.derive_key(owner)).encrypt(nonce, data, owner.encode())

    def decrypt(self, blob: bytes, owner: str) -> bytes:
        """Decrypt master key utility.

        Args:
            blob (bytes): Blob.
            owner (str): Principal or squad responsible for this resource.

        Returns:
            bytes: Decrypt result for MasterKeyUtility.

        Raises:
            ValueError: Invalid encrypted blob.
        """
        start = len(self.MAGIC_HEADER)
        end = start + self.NONCE_LENGTH
        if len(blob) < end + 16 or not blob.startswith(self.MAGIC_HEADER):
            raise ValueError("Invalid encrypted blob")
        return AESGCM(self.derive_key(owner)).decrypt(blob[start:end], blob[end:], owner.encode())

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
