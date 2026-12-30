"""Provide reusable fernet crypto operations.

Import FernetCryptoUtility from utilities.crypto.fernet.

Class:
    FernetCryptoUtility: Provide reusable fernet crypto operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.crypto.fernet import FernetCryptoUtility
    >>> from inspect import signature
    >>> 'data' in signature(FernetCryptoUtility.encrypt).parameters
    True
"""

import os
from typing import Any

from cryptography.fernet import Fernet

from utilities.crypto.abstraction import ICryptoUtility


class FernetCryptoUtility(ICryptoUtility):
    """Provide reusable fernet crypto operations.

    Attributes:
        fernet (Fernet): Fernet.
        entity (str): Name used to identify the component within its layer.

    Methods:
        encrypt(data) (bytes): Encrypt fernet crypto utility.
        decrypt(token) (str): Decrypt fernet crypto utility.

    Example:
        >>> from utilities.crypto.fernet import FernetCryptoUtility
        >>> from inspect import signature
        >>> 'data' in signature(FernetCryptoUtility.encrypt).parameters
        True
    """

    def __init__(
        self,
        encryption_key: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize FernetCryptoUtility with encryption_key, args, kwargs.

        Args:
            encryption_key (str | None): Encryption key.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        raw_key = encryption_key or os.getenv("ENCRYPTION_KEY")
        if not raw_key:
            self._key = None
            self._fernet = None
        else:
            self._key = raw_key.encode() if isinstance(raw_key, str) else raw_key
            self._fernet = Fernet(self._key)

    @property
    def fernet(self) -> Fernet:
        """Return fernet for FernetCryptoUtility.

        Args:
            None.

        Returns:
            Fernet: Fernet returned to the caller.

        Raises:
            ValueError: ENCRYPTION_KEY environment variable is required for FernetCryptoUtility.
        """
        if self._fernet is None:
            raw_key = os.getenv("ENCRYPTION_KEY")
            if not raw_key:
                raise ValueError("ENCRYPTION_KEY environment variable is required for FernetCryptoUtility")
            self._key = raw_key.encode() if isinstance(raw_key, str) else raw_key
            self._fernet = Fernet(self._key)
        return self._fernet

    def encrypt(self, data: str | bytes) -> bytes:
        """Encrypt fernet crypto utility.

        Args:
            data (str | bytes): Input data for this operation.

        Returns:
            bytes: Encrypt result for FernetCryptoUtility.

        Raises:
            None.
        """
        if isinstance(data, str):
            data = data.encode("utf-8")
        return self.fernet.encrypt(data)

    def decrypt(self, token: str | bytes) -> str:
        """Decrypt fernet crypto utility.

        Args:
            token (str | bytes): Token associated with the operation.

        Returns:
            str: Decrypt result for FernetCryptoUtility.

        Raises:
            None.
        """
        if isinstance(token, str):
            token = token.encode("utf-8")
        return self.fernet.decrypt(token).decode("utf-8")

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
        return "FernetCryptoUtility"
