import hashlib
import hmac
import secrets
from typing import Final

from utilities.security.abstraction import ISecurityUtility


# A key is random and long, so a plain SHA-256 is enough to store it safely.
class KeyUtility(ISecurityUtility):
    KEY_BYTES: Final[int] = 32

    def generate(self, length: int = KEY_BYTES) -> str:
        return secrets.token_urlsafe(length)

    def hash(self, key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()

    def matches(self, key: str, key_hash: str) -> bool:
        return hmac.compare_digest(self.hash(key), key_hash)

    @property
    def entity(self) -> str:
        return "KeyUtility"
