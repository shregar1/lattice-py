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
    if encoded is None:
        return ec.generate_private_key(ec.SECP256R1())
    return serialization.load_der_private_key(base64.b64decode(encoded), password=None)


class ECDHUtility(ICryptoUtility):
    SALT: bytes = b"lattice-ecdh-salt"
    INFO: bytes = b"lattice-ecdh"

    def __init__(self, private_key: str | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # Without ECDH_PRIVATE_KEY the key lives only in this process, so it cannot be shared by workers.
        self._key = _private_key(private_key or first_env("ECDH_PRIVATE_KEY"))

    @property
    def public_key(self) -> str:
        encoded = self._key.public_key().public_bytes(
            encoding=serialization.Encoding.DER, format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return base64.b64encode(encoded).decode()

    def _shared_key(self, peer_public_key: str) -> bytes:
        peer = serialization.load_der_public_key(base64.b64decode(peer_public_key.strip()))
        return HKDF(algorithm=hashes.SHA256(), length=32, salt=self.SALT, info=self.INFO).derive(
            self._key.exchange(ec.ECDH(), peer)
        )

    def encrypt(self, data: Any, peer_public_key: str) -> dict[str, Any]:
        iv = secrets.token_bytes(12)
        ciphertext = AESGCM(self._shared_key(peer_public_key)).encrypt(iv, json.dumps(data).encode(), None)
        return {
            "encrypted": True,
            "payload": base64.b64encode(ciphertext).decode(),
            "iv": base64.b64encode(iv).decode(),
            "algorithm": "AES-GCM",
        }

    def decrypt(self, envelope: dict[str, Any], peer_public_key: str) -> Any:
        plaintext = AESGCM(self._shared_key(peer_public_key)).decrypt(
            base64.b64decode(envelope["iv"]), base64.b64decode(envelope["payload"]), None
        )
        return json.loads(plaintext)

    @property
    def entity(self) -> str:
        return type(self).__name__
