"""Define the common interface for utilities.otp.

Extend IOTPUtility when adding implementations to utilities.otp.

Class:
    IOTPUtility: Define the shared OTP utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.otp.abstraction import IOTPUtility
    >>> hasattr(IOTPUtility, "DIGIT_ALPHABET")
    True
"""

import re
import secrets
import string
from abc import abstractmethod

from utilities.abstraction import IUtility


class IOTPUtility(IUtility):
    """Define the shared OTP utility contract.

    Attributes:
        DIGIT_ALPHABET (str): Named value for digit alphabet.
        ALPHABETIC_ALPHABET (str): Named value for alphabetic alphabet.
        ALPHANUMERIC_ALPHABET (str): Named value for alphanumeric alphabet.
        HEX_ALPHABET (str): Named value for hex alphabet.
        DIGIT_LENGTH (int): Named value for digit length.
        ALPHABETIC_LENGTH (int): Named value for alphabetic length.
        ALPHANUMERIC_LENGTH (int): Named value for alphanumeric length.
        HEX_LENGTH (int): Named value for hex length.
        PASSPHRASE_WORD_COUNT (int): Named value for passphrase word count.
        PASSPHRASE_SEPARATOR (str): Named value for passphrase separator.
        WORDS (tuple[str, ...]): Named value for words.
        entity (str): Name used to identify the component within its layer.

    Methods:
        alphabet_regex(alphabet, length) (str): Return alphabet regex for IOTPUtility.
        passphrase_regex(word_count, separator) (str): Return passphrase regex for IOTPUtility.
        generate() (str): Generate IOTP utility.
        validate(value) (bool): Validate IOTP utility.

    Example:
        >>> from utilities.otp.abstraction import IOTPUtility
        >>> hasattr(IOTPUtility, "DIGIT_ALPHABET")
        True
    """

    DIGIT_ALPHABET: str = string.digits

    ALPHABETIC_ALPHABET: str = string.ascii_uppercase

    ALPHANUMERIC_ALPHABET: str = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

    HEX_ALPHABET: str = "0123456789abcdef"

    DIGIT_LENGTH: int = 6
    ALPHABETIC_LENGTH: int = 8
    ALPHANUMERIC_LENGTH: int = 8
    HEX_LENGTH: int = 8
    PASSPHRASE_WORD_COUNT: int = 4
    PASSPHRASE_SEPARATOR: str = "-"

    # Small built-in word list for passphrase generation. 32 short, common
    # English words — enough entropy for a memorable OTP without pulling in
    # a multi-megabyte wordlist. Override via ``words=`` in subclasses.
    WORDS: tuple[str, ...] = (
        "apple",
        "bridge",
        "crane",
        "delta",
        "ember",
        "frost",
        "glade",
        "harbor",
        "ivory",
        "jolly",
        "knack",
        "lemon",
        "maple",
        "noble",
        "ocean",
        "piano",
        "quilt",
        "river",
        "stone",
        "tiger",
        "umbra",
        "vivid",
        "whale",
        "xenon",
        "yacht",
        "zesty",
        "amber",
        "blaze",
        "coral",
        "drift",
        "eagle",
        "fjord",
    )

    @staticmethod
    def alphabet_regex(alphabet: str, length: int) -> str:
        """Return alphabet regex for IOTPUtility.

        Args:
            alphabet (str): Alphabet.
            length (int): Length.

        Returns:
            str: Alphabet regex result for IOTPUtility.

        Raises:
            None.
        """
        return "^[" + alphabet + "]{" + str(length) + "}$"

    @staticmethod
    def passphrase_regex(word_count: int, separator: str) -> str:
        """Return passphrase regex for IOTPUtility.

        Args:
            word_count (int): Word count.
            separator (str): Separator.

        Returns:
            str: Passphrase regex result for IOTPUtility.

        Raises:
            None.
        """
        return r"^([A-Za-z]+" + re.escape(separator) + r"){" + str(word_count - 1) + r"}[A-Za-z]+$"

    def _from_alphabet(self, alphabet: str, length: int) -> str:
        """Return from alphabet for IOTPUtility.

        Args:
            alphabet (str): Alphabet.
            length (int): Length.

        Returns:
            str: From alphabet result for IOTPUtility.

        Raises:
            ValueError: OTP length must be at least 1. OTP alphabet must not be empty.
        """
        if length < 1:
            raise ValueError("OTP length must be at least 1")
        if not alphabet:
            raise ValueError("OTP alphabet must not be empty")
        return "".join(secrets.choice(alphabet) for _ in range(length))

    @abstractmethod
    def generate(self) -> str:
        """Generate IOTP utility.

        Args:
            None.

        Returns:
            str: Generate result for IOTPUtility.

        Raises:
            None.
        """

    @abstractmethod
    def validate(self, value: str) -> bool:
        """Validate IOTP utility.

        Args:
            value (str): Value to process.

        Returns:
            bool: Whether the validate check succeeds.

        Raises:
            None.
        """

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            NotImplementedError: A subclass must supply this operation.
        """
        raise NotImplementedError
