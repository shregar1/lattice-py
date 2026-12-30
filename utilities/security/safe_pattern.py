"""Provide reusable safe pattern operations.

Import SafePatternUtility from utilities.security.safe_pattern.

Class:
    SafePatternUtility: Provide reusable safe pattern operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.safe_pattern import SafePatternUtility
    >>> hasattr(SafePatternUtility, "MAXIMUM_TEXT")
    True
"""

import re
from functools import lru_cache
from re import _constants as signs  # type: ignore[attr-defined]
from re import _parser as parser  # type: ignore[attr-defined]
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.security.abstraction import ISecurityUtility


# A repeat inside a repeat, as in (a+)+$, can keep a processor busy for years on a short text.
class SafePatternUtility(ISecurityUtility):
    """Provide reusable safe pattern operations.

    Attributes:
        MAXIMUM_TEXT (int): Named value for maximum text.
        MAXIMUM_PATTERN (int): Named value for maximum pattern.
        REPEATS (tuple): Named value for repeats.
        entity (str): Name used to identify the component within its layer.

    Methods:
        match(pattern, text, maximum=...) (re.Match[str] | None): Match safe pattern utility.
        compile(pattern) (re.Pattern[str]): Return compile for SafePatternUtility.

    Example:
        >>> from utilities.security.safe_pattern import SafePatternUtility
        >>> hasattr(SafePatternUtility, "MAXIMUM_TEXT")
        True
    """

    MAXIMUM_TEXT = 10_000
    MAXIMUM_PATTERN = 500
    REPEATS = (signs.MAX_REPEAT, signs.MIN_REPEAT)

    # For a pattern from this codebase on a text from outside.
    @classmethod
    def match(cls, pattern: str, text: str, maximum: int = MAXIMUM_TEXT) -> re.Match[str] | None:
        """Match safe pattern utility.

        Args:
            pattern (str): Pattern.
            text (str): Text.
            maximum (int): Maximum.

        Returns:
            re.Match[str] | None: Match result for SafePatternUtility.

        Raises:
            BadInputException: The text cannot be longer than maximum characters.
        """
        if len(text) > maximum:
            raise ExceptionDependency.create(
                BadInputException, f"The text cannot be longer than {maximum} characters"
            )
        return cls.compile(pattern).fullmatch(text)

    # Refuses a pattern that is too long, broken, or has a repeat inside a repeat. This finds the
    # usual kind of trouble, not every kind, so a text from outside is also kept short.
    @staticmethod
    @lru_cache(maxsize=256)
    def compile(pattern: str) -> re.Pattern[str]:
        """Return compile for SafePatternUtility.

        Args:
            pattern (str): Pattern.

        Returns:
            re.Pattern[str]: Compiled returned to the caller.

        Raises:
            BadInputException: The pattern is too long. The pattern is not valid. The pattern repeats a repeat, which can take too long.
        """
        if len(pattern) > SafePatternUtility.MAXIMUM_PATTERN:
            raise ExceptionDependency.create(BadInputException, "The pattern is too long")
        try:
            tree = parser.parse(pattern)
            compiled = re.compile(pattern)
        except (re.error, OverflowError, RecursionError):
            raise ExceptionDependency.create(BadInputException, "The pattern is not valid") from None
        if SafePatternUtility._nests(tree, inside=False):
            raise ExceptionDependency.create(
                BadInputException, "The pattern repeats a repeat, which can take too long"
            )
        return compiled

    @classmethod
    def _nests(cls, node: Any, inside: bool) -> bool:
        """Return nests for SafePatternUtility.

        Args:
            node (Any): Node.
            inside (bool): Inside.

        Returns:
            bool: Whether the nests check succeeds.

        Raises:
            None.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "SafePatternUtility"
