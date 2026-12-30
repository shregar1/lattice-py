import os
from typing import Any

from cryptography.fernet import Fernet

from utilities.crypto.abstraction import ICryptoUtility


class FernetCryptoUtility(ICryptoUtility):
    def __init__(
        self,
        encryption_key: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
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
        if self._fernet is None:
            raw_key = os.getenv("ENCRYPTION_KEY")
            if not raw_key:
                raise ValueError("ENCRYPTION_KEY environment variable is required for FernetCryptoUtility")
            self._key = raw_key.encode() if isinstance(raw_key, str) else raw_key
            self._fernet = Fernet(self._key)
        return self._fernet

    def encrypt(self, data: str | bytes) -> bytes:
        if isinstance(data, str):
            data = data.encode("utf-8")
        return self.fernet.encrypt(data)

    def decrypt(self, token: str | bytes) -> str:
        if isinstance(token, str):
            token = token.encode("utf-8")
        return self.fernet.decrypt(token).decode("utf-8")

    @property
    def entity(self) -> str:
        return "FernetCryptoUtility"
