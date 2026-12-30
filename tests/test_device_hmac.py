"""Test device hmac behavior.

Run these cases with python -m pytest tests/test_device_hmac.py.

Class:
    DeviceHMACTests: Exercise device HMAC behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import os
import secrets
from unittest import TestCase
from unittest.mock import patch

from tests.abstraction import ITest
from utilities.hmac import DeviceHMAC, KEY_ENV


class DeviceHMACTests(ITest, TestCase):
    """Exercise device HMAC behavior.

    Attributes:
        None.

    Methods:
        test_signed_device_is_bound_to_issuer_and_identifier() (None): Verify that signed device is bound to issuer and identifier.
        test_production_requires_a_configured_key() (None): Verify that production requires a configured key.

    Example:
        None.
    """

    def test_signed_device_is_bound_to_issuer_and_identifier(self):
        """Verify that signed device is bound to issuer and identifier.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        signer = DeviceHMAC(secrets.token_bytes(32))
        token = signer.issue()
        version, identifier, signature = token.split(".")
        self.assertEqual(signer.verify(token), identifier)
        other = DeviceHMAC(secrets.token_bytes(32))
        self.assertIsNone(other.verify(token))
        for invalid in (
            None,
            "",
            identifier,
            token.upper(),
            token + "a",
            f"{version}.{'0' * 32}.{signature}",
        ):
            self.assertIsNone(signer.verify(invalid))

    def test_production_requires_a_configured_key(self):
        """Verify that production requires a configured key.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        with patch.dict(os.environ, clear=True):
            with self.assertRaises(ValueError):
                DeviceHMAC.from_env(production=True)
            os.environ[KEY_ENV] = "weak"
            with self.assertRaises(ValueError):
                DeviceHMAC.from_env()
            os.environ[KEY_ENV] = secrets.token_hex(32)
            issued = DeviceHMAC.from_env(production=True).issue()
            self.assertIsNotNone(DeviceHMAC.from_env(production=True).verify(issued))
