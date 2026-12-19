from typing import Any

from factories.abstraction import IFactory
from utilities.otp import (
    AlphabeticOTPUtility,
    AlphanumericOTPUtility,
    DigitOTPUtility,
    HexOTPUtility,
    IOTPUtility,
    PassphraseOTPUtility,
)


class OTPFactory(IFactory[IOTPUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "alphabetic": AlphabeticOTPUtility,
            "alphanumeric": AlphanumericOTPUtility,
            "digit": DigitOTPUtility,
            "hex": HexOTPUtility,
            "passphrase": PassphraseOTPUtility,
        }
