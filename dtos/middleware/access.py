from pydantic import ConfigDict

from constants.api.agent_action import AgentAction
from dtos.middleware.abstraction import IMiddlewareDTO


# What one agent may do. Everything has to be stated, so nothing is allowed by accident.
class AccessDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    read: bool
    write: bool
    delete: bool

    def can(self, action: str) -> bool:
        return {
            AgentAction.READ: self.read,
            AgentAction.WRITE: self.write,
            AgentAction.DELETE: self.delete,
        }.get(action, False)

    @property
    def entity(self) -> str:
        return "AccessDTO"
