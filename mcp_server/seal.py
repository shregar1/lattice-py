import base64
import hashlib
import hmac
import json
import time
from typing import Any

from cryptography.fernet import Fernet, InvalidToken


# Encrypts what would otherwise need a database. Every kind of value has a key of its own, so a
# value made for one purpose is refused for another, and so is one made for another agent.
class Seal:
    def __init__(self, key: str, agent: str) -> None:
        self._key = key.encode()
        self._agent = agent

    def close(self, kind: str, value: dict[str, Any]) -> str:
        return self._fernet(kind).encrypt(json.dumps(value).encode()).decode().rstrip("=")

    def open(self, kind: str, sealed: str) -> dict[str, Any] | None:
        try:
            padded = sealed + "=" * (-len(sealed) % 4)
            value = json.loads(self._fernet(kind).decrypt(padded.encode()))
        except (InvalidToken, ValueError):
            return None
        expires_at = value.get("expires_at")
        return None if expires_at is not None and expires_at <= time.time() else value

    def secret(self, kind: str, text: str) -> str:
        return hmac.new(self._derive(kind), text.encode(), hashlib.sha256).hexdigest()

    def _fernet(self, kind: str) -> Fernet:
        return Fernet(base64.urlsafe_b64encode(self._derive(kind)))

    def _derive(self, kind: str) -> bytes:
        return hmac.new(self._key, f"mcp-seal:{self._agent}:{kind}".encode(), hashlib.sha256).digest()
