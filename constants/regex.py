import re
from collections.abc import Sequence
from typing import Final

from constants.abstraction import IConstant


class Regex(IConstant):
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
        return [
            pattern if isinstance(pattern, re.Pattern) else re.compile(pattern, re.IGNORECASE)
            for pattern in patterns
        ]

    @property
    def entity(self) -> str:
        return type(self).__name__
