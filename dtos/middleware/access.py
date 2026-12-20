from pydantic import ConfigDict

from constants.api.agent_action import AgentAction
from dtos.middleware.abstraction import IMiddlewareDTO
from utilities.pydantic import BooleanField


class AccessDTO(IMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={
            "description": "What one agent may do. Everything has to be stated, so nothing is allowed by accident."
        },
    )

    read: bool = BooleanField.output(description="Whether it may read")
    write: bool = BooleanField.output(description="Whether it may create and change")
    delete: bool = BooleanField.output(description="Whether it may delete")

    def can(self, action: str) -> bool:
        return {
            AgentAction.READ: self.read,
            AgentAction.WRITE: self.write,
            AgentAction.DELETE: self.delete,
        }.get(action, False)

    @property
    def entity(self) -> str:
        return "AccessDTO"
