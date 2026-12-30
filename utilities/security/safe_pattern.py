import re
from functools import lru_cache
from re import _constants as signs  # type: ignore[attr-defined]
from re import _parser as parser  # type: ignore[attr-defined]
from typing import Any

from exceptions.http import BadInputException
from utilities.security.abstraction import ISecurityUtility


# A repeat inside a repeat, as in (a+)+$, can keep a processor busy for years on a short text.
class SafePatternUtility(ISecurityUtility):
    MAXIMUM_TEXT = 10_000
    MAXIMUM_PATTERN = 500
    REPEATS = (signs.MAX_REPEAT, signs.MIN_REPEAT)

    # For a pattern from this codebase on a text from outside.
    @classmethod
    def match(cls, pattern: str, text: str, maximum: int = MAXIMUM_TEXT) -> re.Match[str] | None:
        if len(text) > maximum:
            raise BadInputException(f"The text cannot be longer than {maximum} characters")
        return cls.compile(pattern).fullmatch(text)

    # Refuses a pattern that is too long, broken, or has a repeat inside a repeat. This finds the
    # usual kind of trouble, not every kind, so a text from outside is also kept short.
    @staticmethod
    @lru_cache(maxsize=256)
    def compile(pattern: str) -> re.Pattern[str]:
        if len(pattern) > SafePatternUtility.MAXIMUM_PATTERN:
            raise BadInputException("The pattern is too long")
        try:
            tree = parser.parse(pattern)
            compiled = re.compile(pattern)
        except (re.error, OverflowError, RecursionError):
            raise BadInputException("The pattern is not valid") from None
        if SafePatternUtility._nests(tree, inside=False):
            raise BadInputException("The pattern repeats a repeat, which can take too long")
        return compiled

    @classmethod
    def _nests(cls, node: Any, inside: bool) -> bool:
        if isinstance(node, parser.SubPattern):
            return any(cls._nests(part, inside) for part in node.data)
        if isinstance(node, tuple) and len(node) == 2 and node[0] in cls.REPEATS:
            _, most, body = node[1]
            grows = most is signs.MAXREPEAT or most > 10
            return (inside and grows) or cls._nests(body, inside or grows)
        if isinstance(node, (tuple, list)):
            return any(cls._nests(part, inside) for part in node)
        return False

    @property
    def entity(self) -> str:
        return "SafePatternUtility"
