"""Provide reusable passphrase OTP operations.

Import PassphraseOTPUtility from utilities.otp.passphrase.

Class:
    PassphraseOTPUtility: Provide reusable passphrase OTP operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.otp.passphrase import PassphraseOTPUtility
    >>> callable(PassphraseOTPUtility.generate)
    True
"""

import re
import secrets
from typing import Any

from utilities.otp.abstraction import IOTPUtility


class PassphraseOTPUtility(IOTPUtility):
    """Provide reusable passphrase OTP operations.

    Attributes:
        word_count (int): Word count.
        separator (str): Separator.
        regex (Any): Regex.
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate() (str): Generate passphrase OTP utility.
        validate(value) (bool): Validate passphrase OTP utility.

    Example:
        >>> from utilities.otp.passphrase import PassphraseOTPUtility
        >>> callable(PassphraseOTPUtility.generate)
        True
    """

    def __init__(
        self,
        word_count: int = IOTPUtility.PASSPHRASE_WORD_COUNT,
        separator: str = IOTPUtility.PASSPHRASE_SEPARATOR,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize PassphraseOTPUtility.

        Args:
            word_count (int): Word count.
            separator (str): Separator.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.word_count = int(word_count)
        self.separator = separator
        self.regex = self.passphrase_regex(word_count=self.word_count, separator=self.separator)

    def generate(self) -> str:
        """Generate passphrase OTP utility.

        Args:
            None.

        Returns:
            str: Otp returned to the caller.

        Raises:
            ValueError: Passphrase word count must be at least 1. Generated OTP does not match the expected format.
        """
        if self.word_count < 1:
            raise ValueError("Passphrase word count must be at least 1")
        words = tuple(secrets.choice(self.WORDS) for _ in range(self.word_count))
        otp = self.separator.join(words)
        if not self.validate(otp):
            raise ValueError("Generated OTP does not match the expected format")
        return otp

    def validate(self, value: str) -> bool:
        """Validate passphrase OTP utility.

        Args:
            value (str): Value to process.

        Returns:
            bool: Whether the validate check succeeds.

        Raises:
            None.
        """
        return re.fullmatch(self.regex, value or "") is not None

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
        return "PassphraseOTPUtility"
