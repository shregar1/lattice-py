"""Provide reusable ECDH operations.

Import ECDHUtility from utilities.crypto.ecdh.

Class:
    ECDHUtility: Provide reusable ECDH operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.crypto.ecdh import ECDHUtility
    >>> hasattr(ECDHUtility, "SALT")
    True
"""

import base64
import json
import secrets
from functools import lru_cache
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from utilities.crypto.abstraction import ICryptoUtility
from utilities.env import first_env


@lru_cache(maxsize=4)
def _private_key(encoded: str | None) -> ec.EllipticCurvePrivateKey:
    """Return private key.

    Args:
        encoded (str | None): Encoded.

    Returns:
        ec.EllipticCurvePrivateKey: Private key result.

    Raises:
        None.
    """
    if encoded is None:
        return ec.generate_private_key(ec.SECP256R1())
    return serialization.load_der_private_key(base64.b64decode(encoded), password=None)


class ECDHUtility(ICryptoUtility):
    """Provide reusable ECDH operations.

    Attributes:
        SALT (bytes): Named value for salt.
        INFO (bytes): Named value for info.
        public_key (str): Public key.
        entity (str): Name used to identify the component within its layer.

    Methods:
        encrypt(data, peer_public_key) (dict[str, Any]): Encrypt ECDH utility.
        decrypt(envelope, peer_public_key) (Any): Decrypt ECDH utility.

    Example:
        >>> from utilities.crypto.ecdh import ECDHUtility
        >>> hasattr(ECDHUtility, "SALT")
        True
    """

    SALT: bytes = b"lattice-ecdh-salt"
    INFO: bytes = b"lattice-ecdh"

    def __init__(self, private_key: str | None = None, *args: Any, **kwargs: Any) -> None:
        """Initialize ECDHUtility with private_key, args, kwargs.

        Args:
            private_key (str | None): Private key.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        # Without ECDH_PRIVATE_KEY the key lives only in this process, so it cannot be shared by workers.
        self._key = _private_key(private_key or first_env("ECDH_PRIVATE_KEY"))

    @property
    def public_key(self) -> str:
        """Return public key for ECDHUtility.

        Args:
            None.

        Returns:
            str: Public key result for ECDHUtility.

        Raises:
            None.
        """
        encoded = self._key.public_key().public_bytes(
            encoding=serialization.Encoding.DER, format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return base64.b64encode(encoded).decode()

    def _shared_key(self, peer_public_key: str) -> bytes:
        """Return shared key for ECDHUtility.

        Args:
            peer_public_key (str): Peer public key.

        Returns:
            bytes: Shared key result for ECDHUtility.

        Raises:
            None.
        """
        peer = serialization.load_der_public_key(base64.b64decode(peer_public_key.strip()))
        return HKDF(algorithm=hashes.SHA256(), length=32, salt=self.SALT, info=self.INFO).derive(
            self._key.exchange(ec.ECDH(), peer)
        )

    def encrypt(self, data: Any, peer_public_key: str) -> dict[str, Any]:
        """Encrypt ECDH utility.

        Args:
            data (Any): Input data for this operation.
            peer_public_key (str): Peer public key.

        Returns:
            dict[str, Any]: Encrypt result for ECDHUtility.

        Raises:
            None.
        """
        iv = secrets.token_bytes(12)
        ciphertext = AESGCM(self._shared_key(peer_public_key)).encrypt(iv, json.dumps(data).encode(), None)
        return {
            "encrypted": True,
            "payload": base64.b64encode(ciphertext).decode(),
            "iv": base64.b64encode(iv).decode(),
            "algorithm": "AES-GCM",
        }

    def decrypt(self, envelope: dict[str, Any], peer_public_key: str) -> Any:
        """Decrypt ECDH utility.

        Args:
            envelope (dict[str, Any]): Envelope.
            peer_public_key (str): Peer public key.

        Returns:
            Any: Decrypt result for ECDHUtility.

        Raises:
            None.
        """
        plaintext = AESGCM(self._shared_key(peer_public_key)).decrypt(
            base64.b64decode(envelope["iv"]), base64.b64decode(envelope["payload"]), None
        )
        return json.loads(plaintext)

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
        return type(self).__name__
