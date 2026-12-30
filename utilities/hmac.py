"""Issue and verify opaque device credentials independently of bearer authentication."""

import hashlib
import hmac
import os
import re
import secrets

from utilities.abstraction import IUtility

KEY_ENV = "LATTICE_DEVICE_HMAC_KEY"
_DOMAIN = b"lattice/device/v1\x00"
_LOCAL_KEY = secrets.token_bytes(32)
DEVICE_PATTERN = r"^v1\.[0-9a-f]{32}\.[0-9a-f]{64}$"


class DeviceHMAC(IUtility):
    def __init__(self, key: bytes):
        if len(key) != 32:
            raise ValueError("Device signing requires a 32-byte key")
        self._key = key

    @classmethod
    def from_env(cls, *, production: bool = False):
        value = os.getenv(KEY_ENV)
        if value is None and not production:
            return cls(_LOCAL_KEY)
        if not value or not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError(f"Set {KEY_ENV} to 64 hexadecimal characters")
        return cls(bytes.fromhex(value))

    def _tag(self, identifier: str) -> str:
        return hmac.new(self._key, _DOMAIN + identifier.encode("ascii"), hashlib.sha256).hexdigest()

    def issue(self) -> str:
        identifier = secrets.token_hex(16)
        return f"v1.{identifier}.{self._tag(identifier)}"

    def verify(self, value: str | None) -> str | None:
        if not value or not re.fullmatch(DEVICE_PATTERN, value):
            return None
        _, identifier, signature = value.split(".")
        return identifier if hmac.compare_digest(signature, self._tag(identifier)) else None


if __name__ == "__main__":
    print(DeviceHMAC.from_env(production=True).issue())
