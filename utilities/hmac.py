"""Issue and verify opaque device credentials independently of bearer authentication.

Import DeviceHMAC, KEY_ENV, DEVICE_PATTERN from utilities.hmac.

Class:
    DeviceHMAC: Issue and verify signed device identifiers.

Method:
    None.

Var:
    KEY_ENV (str): Named value for key env.
    DEVICE_PATTERN (str): Named value for device pattern.

Example:
    >>> from utilities.hmac import DeviceHMAC
    >>> from inspect import signature
    >>> 'production' in signature(DeviceHMAC.from_env).parameters
    True
"""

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
    """Issue and verify signed device identifiers.

    Attributes:
        None.

    Methods:
        from_env(*, production=False) (Any): Load DeviceHMAC settings from the environment.
        issue() (str): Sign a fresh random device identifier.
        verify(value) (str | None): Return the device identifier only when the credential is valid.

    Example:
        >>> from utilities.hmac import DeviceHMAC
        >>> from inspect import signature
        >>> 'production' in signature(DeviceHMAC.from_env).parameters
        True
    """

    def __init__(self, key: bytes):
        """Initialize DeviceHMAC with key.

        Args:
            key (bytes): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            ValueError: Device signing requires a 32-byte key.
        """
        if len(key) != 32:
            raise ValueError("Device signing requires a 32-byte key")
        self._key = key

    @classmethod
    def from_env(cls, *, production: bool = False):
        """Load DeviceHMAC settings from the environment.

        Args:
            production (bool): Production.

        Returns:
            Any: From env result for DeviceHMAC.

        Raises:
            ValueError: Set KEY ENV to 64 hexadecimal characters.
        """
        value = os.getenv(KEY_ENV)
        if value is None and not production:
            return cls(_LOCAL_KEY)
        if not value or not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError(f"Set {KEY_ENV} to 64 hexadecimal characters")
        return cls(bytes.fromhex(value))

    def _tag(self, identifier: str) -> str:
        """Return tag for DeviceHMAC.

        Args:
            identifier (str): Identifier.

        Returns:
            str: Tag result for DeviceHMAC.

        Raises:
            None.
        """
        return hmac.new(self._key, _DOMAIN + identifier.encode("ascii"), hashlib.sha256).hexdigest()

    def issue(self) -> str:
        """Sign a fresh random device identifier.

        Args:
            None.

        Returns:
            str: Issue result for DeviceHMAC.

        Raises:
            None.
        """
        identifier = secrets.token_hex(16)
        return f"v1.{identifier}.{self._tag(identifier)}"

    def verify(self, value: str | None) -> str | None:
        """Return the device identifier only when the credential is valid.

        Args:
            value (str | None): Value to process.

        Returns:
            str | None: Verify result for DeviceHMAC.

        Raises:
            None.
        """
        if not value or not re.fullmatch(DEVICE_PATTERN, value):
            return None
        _, identifier, signature = value.split(".")
        return identifier if hmac.compare_digest(signature, self._tag(identifier)) else None


if __name__ == "__main__":
    print(DeviceHMAC.from_env(production=True).issue())
