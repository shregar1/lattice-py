import re
import secrets
from typing import Any

from utilities.otp.abstraction import IOTPUtility


class PassphraseOTPUtility(IOTPUtility):
    def __init__(
        self,
        word_count: int = IOTPUtility.PASSPHRASE_WORD_COUNT,
        separator: str = IOTPUtility.PASSPHRASE_SEPARATOR,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.word_count = int(word_count)
        self.separator = separator
        self.regex = self.passphrase_regex(word_count=self.word_count, separator=self.separator)

    def generate(self) -> str:
        if self.word_count < 1:
            raise ValueError("Passphrase word count must be at least 1")
        words = tuple(secrets.choice(self.WORDS) for _ in range(self.word_count))
        otp = self.separator.join(words)
        if not self.validate(otp):
            raise ValueError("Generated OTP does not match the expected format")
        return otp

    def validate(self, value: str) -> bool:
        return re.fullmatch(self.regex, value or "") is not None

    @property
    def entity(self) -> str:
        return "PassphraseOTPUtility"
