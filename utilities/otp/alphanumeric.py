import re
from typing import Any

from utilities.otp.abstraction import IOTPUtility


class AlphanumericOTPUtility(IOTPUtility):
    def __init__(
        self,
        length: int = IOTPUtility.ALPHANUMERIC_LENGTH,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.length = int(length)
        self.regex = self.alphabet_regex(self.ALPHANUMERIC_ALPHABET, self.length)

    def generate(self) -> str:
        otp = self._from_alphabet(self.ALPHANUMERIC_ALPHABET, self.length)
        if not self.validate(otp):
            raise ValueError("Generated OTP does not match the expected format")
        return otp

    def validate(self, value: str) -> bool:
        return re.fullmatch(self.regex, value or "") is not None

    @property
    def entity(self) -> str:
        return "AlphanumericOTPUtility"
