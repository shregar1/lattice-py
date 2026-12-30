import hashlib
import secrets

from utilities.crypto.abstraction import ICryptoUtility


class CryptoUtility(ICryptoUtility):
    def sha256(self, data: bytes | str) -> str:
        return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()

    def random_token(self, length: int = 32) -> str:
        return secrets.token_urlsafe(length)

    def random_bytes(self, length: int = 32) -> bytes:
        return secrets.token_bytes(length)

    def random_hex(self, length: int = 16) -> str:
        return secrets.token_hex(length)

    @property
    def entity(self) -> str:
        return type(self).__name__
