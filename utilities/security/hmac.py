"""Provide reusable HMAC operations.

Import HMACUtility from utilities.security.hmac.

Class:
    HMACUtility: Provide reusable HMAC operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.hmac import HMACUtility
    >>> from inspect import signature
    >>> 'key' in signature(HMACUtility.generate).parameters
    True
"""

import hashlib
import hmac

from utilities.security.abstraction import ISecurityUtility


class HMACUtility(ISecurityUtility):
    """Provide reusable HMAC operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate(key, data, algorithm='sha256') (str): Generate HMAC utility.
        verify(key, data, signature, algorithm='sha256') (bool): Verify HMAC utility.

    Example:
        >>> from utilities.security.hmac import HMACUtility
        >>> from inspect import signature
        >>> 'key' in signature(HMACUtility.generate).parameters
        True
    """

    def generate(self, key: bytes | str, data: bytes | str, algorithm: str = "sha256") -> str:
        """Generate HMAC utility.

        Args:
            key (bytes | str): Lookup key for the requested entry.
            data (bytes | str): Input data for this operation.
            algorithm (str): Algorithm.

        Returns:
            str: Generate result for HMACUtility.

        Raises:
            None.
        """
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
        """Verify HMAC utility.

        Args:
            key (bytes | str): Lookup key for the requested entry.
            data (bytes | str): Input data for this operation.
            signature (str): Signature.
            algorithm (str): Algorithm.

        Returns:
            bool: Whether the verify check succeeds.

        Raises:
            None.
        """
        expected = self.generate(key, data, algorithm=algorithm)
        return hmac.compare_digest(expected, signature)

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
        return "HMACUtility"
