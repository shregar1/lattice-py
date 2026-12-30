import hashlib
import hmac

from utilities.security.abstraction import ISecurityUtility


class HMACUtility(ISecurityUtility):
    def generate(self, key: bytes | str, data: bytes | str, algorithm: str = "sha256") -> str:
        k = key.encode() if isinstance(key, str) else key
        d = data.encode() if isinstance(data, str) else data
        digestmod = getattr(hashlib, algorithm.lower(), hashlib.sha256)
        return hmac.new(k, d, digestmod).hexdigest()

    def verify(
        self,
        key: bytes | str,
        data: bytes | str,
        signature: str,
        algorithm: str = "sha256",
    ) -> bool:
        expected = self.generate(key, data, algorithm=algorithm)
        return hmac.compare_digest(expected, signature)

    @property
    def entity(self) -> str:
        return "HMACUtility"
