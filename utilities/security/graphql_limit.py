"""Provide reusable graph QL limit operations.

Import GraphQLLimitUtility from utilities.security.graphql_limit.

Class:
    GraphQLLimitUtility: Provide reusable graph QL limit operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.graphql_limit import GraphQLLimitUtility
    >>> hasattr(GraphQLLimitUtility, "MAXIMUM_TEXT")
    True
"""

import re
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.security.abstraction import ISecurityUtility


# One GraphQL request can hold the same operation a thousand times under different names, and
# a limit for each request sees one. Call it before the request is run.
class GraphQLLimitUtility(ISecurityUtility):
    """Provide reusable graph QL limit operations.

    Attributes:
        MAXIMUM_TEXT (int): Named value for maximum text.
        MAXIMUM_ALIASES (int): Named value for maximum aliases.
        MAXIMUM_FIELDS (int): Named value for maximum fields.
        MAXIMUM_SPREADS (int): Named value for maximum spreads.
        MAXIMUM_DEPTH (int): Named value for maximum depth.
        TOKEN (Any): Named value for token.
        entity (str): Name used to identify the component within its layer.

    Methods:
        check(query) (None): Check graph QL limit utility.

    Example:
        >>> from utilities.security.graphql_limit import GraphQLLimitUtility
        >>> hasattr(GraphQLLimitUtility, "MAXIMUM_TEXT")
        True
    """

    MAXIMUM_TEXT = 20_000
    MAXIMUM_ALIASES = 10
    MAXIMUM_FIELDS = 200
    MAXIMUM_SPREADS = 20
    MAXIMUM_DEPTH = 10
    TOKEN = re.compile(
        r'"""(?:[^"\\]|\\.|"(?!""))*"""|"(?:[^"\\\n]|\\.)*"|#[^\n]*|\.\.\.|[A-Za-z_]\w*|[{}():@$]', re.DOTALL
    )

    @classmethod
    def check(cls, query: Any) -> None:
        """Check graph QL limit utility.

        Args:
            query (Any): Query.

        Returns:
            None.

        Raises:
            BadInputException: Send one query of a normal length. The query is not complete. The query asks for too much at once.
        """
        if not isinstance(query, str) or len(query) > cls.MAXIMUM_TEXT:
            raise ExceptionDependency.create(BadInputException, "Send one query of a normal length")
        words = [word for word in cls.TOKEN.findall(query) if word[0] not in '"#']
        depth = brackets = deepest = total = aliases = fields = spreads = operations = 0
        for place, word in enumerate(words):
            if word in "()":
                brackets += 1 if word == "(" else -1
            elif brackets:
                continue
            elif word == "{":
                if depth == 0:
                    start = words[place - 1] if place else "}"
                    operations += cls._opens_operation(words, place, start)
                    # Fragments can hide depth, so the depths of all parts are added up.
                    total, deepest = total + deepest, 0
                depth += 1
                deepest = max(deepest, depth)
            elif word == "}":
                depth -= 1
            elif depth and word == "...":
                spreads += 1
            elif depth and word == ":":
                aliases += 1
            elif depth and word not in "@$":
                fields += 1
        if brackets or depth:
            raise ExceptionDependency.create(BadInputException, "The query is not complete")
        if (
            operations > 1
            or aliases > cls.MAXIMUM_ALIASES
            or fields > cls.MAXIMUM_FIELDS
            or spreads > cls.MAXIMUM_SPREADS
            or total + deepest > cls.MAXIMUM_DEPTH
        ):
            raise ExceptionDependency.create(BadInputException, "The query asks for too much at once")

    # Goes back to the end of the part before, to see whether this part is a fragment.
    @staticmethod
    def _opens_operation(words: list, place: int, start: str) -> bool:
        """Return opens operation for GraphQLLimitUtility.

        Args:
            words (list): Words.
            place (int): Place.
            start (str): Start.

        Returns:
            bool: Whether the opens operation check succeeds.

        Raises:
            None.
        """
        while place and words[place - 1] != "}":
            place -= 1
        return words[place] != "fragment"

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
        return "GraphQLLimitUtility"
