import hashlib
import hmac
import secrets

from utilities.abstraction import IUtility


# A key is random and long, so a plain SHA-256 is enough to store it safely.
class AgentKeyUtility(IUtility):
    KEY_BYTES = 32

    def generate(self) -> str:
        return secrets.token_urlsafe(self.KEY_BYTES)

    def hash(self, key: str) -> str:
        return hashlib.sha256(key.encode()).hexdigest()

    def matches(self, key: str, key_hash: str) -> bool:
        return hmac.compare_digest(self.hash(key), key_hash)

    @property
    def entity(self) -> str:
        return "AgentKeyUtility"
