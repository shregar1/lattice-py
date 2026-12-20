from typing import Final

from constants.api.abstraction import IAPIConstant
from constants.api.agent_action import AgentAction
from dtos.middleware.agent import AgentAccessDTO


class APIAgentAccess(IAPIConstant):
    READ: Final[AgentAccessDTO] = AgentAccessDTO(action=AgentAction.READ)
    WRITE: Final[AgentAccessDTO] = AgentAccessDTO(action=AgentAction.WRITE)
    DELETE: Final[AgentAccessDTO] = AgentAccessDTO(action=AgentAction.DELETE)
    LOGIN: Final[AgentAccessDTO] = AgentAccessDTO(action=AgentAction.LOGIN)
    NOT_ALLOWED: Final[AgentAccessDTO] = AgentAccessDTO(action=None)
    # To keep one agent away from an API that others may use:
    # AgentAccessDTO(action=AgentAction.WRITE, blocked=[Agent.NAME])

    @property
    def entity(self) -> str:
        return "APIAgentAccess"
