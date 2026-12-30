"""Define the supported values for regex.

Import Regex from constants.regex.

Class:
    Regex: Define the supported values for regex.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.regex import Regex
    >>> hasattr(Regex, "XSS")
    True
"""

import re
from collections.abc import Sequence
from typing import Final

from constants.abstraction import IConstant


class Regex(IConstant):
    """Define the supported values for regex.

    Attributes:
        XSS (Final[str]): Named value for xss.
        SQL_INJECTION (Final[str]): Named value for sql injection.
        SSN (Final[str]): Named value for ssn.
        CARD (Final[str]): Named value for card.
        SECRET_NAMES (Final[tuple[str, ...]]): Named value for secret names.
        SECRET_VALUES (Final[tuple[str, ...]]): Named value for secret values.
        entity (str): Name used to identify the component within its layer.

    Methods:
        compile_patterns(patterns) (list[re.Pattern[str]]): Return compile patterns for Regex.

    Example:
        >>> from constants.regex import Regex
        >>> hasattr(Regex, "XSS")
        True
    """

    XSS: Final[str] = r"<script|javascript:|onload=|onerror=|<iframe|<img"
    SQL_INJECTION: Final[str] = r"UNION\s+SELECT|DROP\s+TABLE|ALTER\s+TABLE|DELETE\s+FROM|--|/\*"
    SSN: Final[str] = r"^\d{3}-\d{2}-\d{4}$"
    CARD: Final[str] = r"^\d{13,19}$"
    SECRET_NAMES: Final[tuple[str, ...]] = (
        r"api_?key|secret|access_token|auth_token|private_key|password|bearer_token",
    )
    SECRET_VALUES: Final[tuple[str, ...]] = (
        r"^sk_(live|test)_[a-z0-9]{16,}$",
        r"^ghp_[a-z0-9]{20,}$",
        r"^eyJ[a-z0-9_-]{10,}\.[a-z0-9_-]{10,}\.[a-z0-9_-]{10,}$",
    )

    @staticmethod
    def compile_patterns(patterns: Sequence[str | re.Pattern[str]]) -> list[re.Pattern[str]]:
        """Return compile patterns for Regex.

        Args:
            patterns (Sequence[str | re.Pattern[str]]): Patterns.

        Returns:
            list[re.Pattern[str]]: Compile patterns result for Regex.

        Raises:
            None.
        """
        return [
            pattern if isinstance(pattern, re.Pattern) else re.compile(pattern, re.IGNORECASE)
            for pattern in patterns
        ]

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
        return type(self).__name__
