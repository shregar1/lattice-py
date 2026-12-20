from typing import Annotated, Self

from pydantic import ConfigDict, model_validator

from constants.api.agent_action import AgentAction
from constants.layer.agent import Agent
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import one_of


class AgentAccessDTO(IMiddlewareDTO):
    model_config = ConfigDict(extra="forbid", frozen=True)

    # What an agent must be allowed to do to use the API. None: no agent may use it.
    action: Annotated[str, one_of(AgentAction)] | None
    # The agents that may not use it, even though others may.
    blocked: frozenset[Annotated[str, one_of(Agent)]] = frozenset()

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
