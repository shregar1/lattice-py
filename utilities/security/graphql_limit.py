import re
from typing import Any

from exceptions.http import BadInputException
from utilities.security.abstraction import ISecurityUtility


# One GraphQL request can hold the same operation a thousand times under different names, and
# a limit for each request sees one. Call it before the request is run.
class GraphQLLimitUtility(ISecurityUtility):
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
        if not isinstance(query, str) or len(query) > cls.MAXIMUM_TEXT:
            raise BadInputException("Send one query of a normal length")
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
            raise BadInputException("The query is not complete")
        if (
            operations > 1
            or aliases > cls.MAXIMUM_ALIASES
            or fields > cls.MAXIMUM_FIELDS
            or spreads > cls.MAXIMUM_SPREADS
            or total + deepest > cls.MAXIMUM_DEPTH
        ):
            raise BadInputException("The query asks for too much at once")

    # Goes back to the end of the part before, to see whether this part is a fragment.
    @staticmethod
    def _opens_operation(words: list, place: int, start: str) -> bool:
        while place and words[place - 1] != "}":
            place -= 1
        return words[place] != "fragment"

    @property
    def entity(self) -> str:
        return "GraphQLLimitUtility"
