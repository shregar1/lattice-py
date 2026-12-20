from inspect import getmembers
from typing import Final

from constants.abstraction import IConstant
from constants.api.definition import APIDefinition
from constants.http import HTTPHeader
from dtos.middleware.api import APIDTO


class AgentAccess(IConstant):
    APIS: Final[tuple[APIDTO, ...]] = tuple(
        definition for _, definition in getmembers(APIDefinition) if isinstance(definition, APIDTO)
    )
    # A model picks the wrong tool more often when it has more than about 30 to 50 of them.
    MAX_TOOLS: Final[int] = 50
    # Any of these makes the call an agent's, and then all three are needed.
    HEADERS: Final[tuple[str, ...]] = (
        HTTPHeader.X_AGENT,
        HTTPHeader.X_AGENT_KEY,
        HTTPHeader.X_MCP_KEY,
    )

    @property
    def entity(self) -> str:
        return "AgentAccess"
