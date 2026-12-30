"""Define seal for seal.

Import Seal from mcp_server.seal.

Class:
    Seal: Define seal for seal.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.seal import Seal
    >>> from inspect import signature
    >>> 'kind' in signature(Seal.close).parameters
    True
"""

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
    """Define seal for seal.

    Attributes:
        None.

    Methods:
        close(kind, value) (str): Close seal.
        open(kind, sealed) (dict[str, Any] | None): Open seal.
        secret(kind, text) (str): Return secret for Seal.

    Example:
        >>> from mcp_server.seal import Seal
        >>> from inspect import signature
        >>> 'kind' in signature(Seal.close).parameters
        True
    """

    def __init__(self, key: str, agent: str) -> None:
        """Initialize Seal with key, agent.

        Args:
            key (str): Lookup key for the requested entry.
            agent (str): Agent.

        Returns:
            None.

        Raises:
            None.
        """
        self._key = key.encode()
        self._agent = agent

    def close(self, kind: str, value: dict[str, Any]) -> str:
        """Close seal.

        Args:
            kind (str): Kind.
            value (dict[str, Any]): Value to process.

        Returns:
            str: Close result for Seal.

        Raises:
            None.
        """
        return self._fernet(kind).encrypt(json.dumps(value).encode()).decode().rstrip("=")

    def open(self, kind: str, sealed: str) -> dict[str, Any] | None:
        """Open seal.

        Args:
            kind (str): Kind.
            sealed (str): Sealed.

        Returns:
            dict[str, Any] | None: Open result for Seal.

        Raises:
            None.
        """
        try:
            padded = sealed + "=" * (-len(sealed) % 4)
            value = json.loads(self._fernet(kind).decrypt(padded.encode()))
        except (InvalidToken, ValueError):
            return None
        expires_at = value.get("expires_at")
        return None if expires_at is not None and expires_at <= time.time() else value

    def secret(self, kind: str, text: str) -> str:
        """Return secret for Seal.

        Args:
            kind (str): Kind.
            text (str): Text.

        Returns:
            str: Secret result for Seal.

        Raises:
            None.
        """
        return hmac.new(self._derive(kind), text.encode(), hashlib.sha256).hexdigest()

    def _fernet(self, kind: str) -> Fernet:
        """Return fernet for Seal.

        Args:
            kind (str): Kind.

        Returns:
            Fernet: Fernet result for Seal.

        Raises:
            None.
        """
        return Fernet(base64.urlsafe_b64encode(self._derive(kind)))

    def _derive(self, kind: str) -> bytes:
        """Derive seal.

        Args:
            kind (str): Kind.

        Returns:
            bytes: Derive result for Seal.

        Raises:
            None.
        """
        return hmac.new(self._key, f"mcp-seal:{self._agent}:{kind}".encode(), hashlib.sha256).digest()
