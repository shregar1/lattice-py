"""Provide reusable alphanumeric OTP operations.

Import AlphanumericOTPUtility from utilities.otp.alphanumeric.

Class:
    AlphanumericOTPUtility: Provide reusable alphanumeric OTP operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.otp.alphanumeric import AlphanumericOTPUtility
    >>> callable(AlphanumericOTPUtility.generate)
    True
"""

import re
from typing import Any

from utilities.otp.abstraction import IOTPUtility


class AlphanumericOTPUtility(IOTPUtility):
    """Provide reusable alphanumeric OTP operations.

    Attributes:
        length (int): Length.
        regex (Any): Regex.
        entity (str): Name used to identify the component within its layer.

    Methods:
        generate() (str): Generate alphanumeric OTP utility.
        validate(value) (bool): Validate alphanumeric OTP utility.

    Example:
        >>> from utilities.otp.alphanumeric import AlphanumericOTPUtility
        >>> callable(AlphanumericOTPUtility.generate)
        True
    """

    def __init__(
        self,
        length: int = IOTPUtility.ALPHANUMERIC_LENGTH,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize AlphanumericOTPUtility with length, args, kwargs.

        Args:
            length (int): Length.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.length = int(length)
        self.regex = self.alphabet_regex(self.ALPHANUMERIC_ALPHABET, self.length)

    def generate(self) -> str:
        """Generate alphanumeric OTP utility.

        Args:
            None.

        Returns:
            str: Otp returned to the caller.

        Raises:
            ValueError: Generated OTP does not match the expected format.
        """
        otp = self._from_alphabet(self.ALPHANUMERIC_ALPHABET, self.length)
        if not self.validate(otp):
            raise ValueError("Generated OTP does not match the expected format")
        return otp

    def validate(self, value: str) -> bool:
        """Validate alphanumeric OTP utility.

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
        return "AlphanumericOTPUtility"
