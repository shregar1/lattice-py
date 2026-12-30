import os
import secrets
from unittest import TestCase
from unittest.mock import patch

from tests.abstraction import ITest
from utilities.hmac import DeviceHMAC, KEY_ENV


class DeviceHMACTests(ITest, TestCase):
    def test_signed_device_is_bound_to_issuer_and_identifier(self):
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
        with patch.dict(os.environ, clear=True):
            with self.assertRaises(ValueError):
                DeviceHMAC.from_env(production=True)
            os.environ[KEY_ENV] = "weak"
            with self.assertRaises(ValueError):
                DeviceHMAC.from_env()
            os.environ[KEY_ENV] = secrets.token_hex(32)
            issued = DeviceHMAC.from_env(production=True).issue()
            self.assertIsNotNone(DeviceHMAC.from_env(production=True).verify(issued))
