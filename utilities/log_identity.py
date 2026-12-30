"""Process-scoped correlation. Deliberately rotate the key on restart."""

import hmac
import secrets

_KEY = secrets.token_bytes(32)


def log_identity(field: str, value: str | None) -> str:
    if not value:
        return "-"
    return "hmac-" + hmac.digest(_KEY, f"{field}:{value}".encode(), "sha256").hex()[:32]
