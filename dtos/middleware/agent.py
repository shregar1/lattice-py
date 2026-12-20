from typing import Annotated, Self

from pydantic import ConfigDict, model_validator

from constants.api.agent_action import AgentAction
from constants.layer.agent import Agent
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import one_of
from utilities.pydantic import ListField, StringField


class AgentAccessDTO(IMiddlewareDTO):
    model_config = ConfigDict(
        extra="forbid", frozen=True, json_schema_extra={"description": "Which agents may use an API."}
    )

    action: Annotated[str, one_of(AgentAction)] | None = StringField.output(
        description="What an agent must be allowed to do to use the API. Null: no agent may use it."
    )
    blocked: frozenset[Annotated[str, one_of(Agent)]] = ListField.output(
        default=frozenset(), description="Agents that may not use it, even though others may"
    )

    @model_validator(mode="after")
    def _blocks_only_when_allowed(self) -> Self:
        if self.blocked and self.action is None:
            raise ValueError("No agent may use this API, so there is none to block")
        return self

    @property
    def is_tool(self) -> bool:
        return self.action is not None and self.action != AgentAction.LOGIN

    @property
    def entity(self) -> str:
        return "AgentAccessDTO"
