from collections.abc import Collection, Sequence
from typing import Any

from configurations.auth.agent import AgentConfiguration
from constants.middleware.agent import AgentAccess
from dtos.middleware.api import APIDTO
from utilities.abstraction import IUtility


class AgentToolUtility(IUtility):
    def __init__(
        self,
        *args: Any,
        agent_configuration: AgentConfiguration | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.agents = (agent_configuration or AgentConfiguration.get_instance()).config.agents

    def tools(
        self,
        agent: str,
        user_type: str,
        tags: Collection[str] | None = None,
        apis: Sequence[APIDTO] = AgentAccess.APIS,
    ) -> list[APIDTO]:
        return [
            api
            for api in apis
            if (tags is None or not set(tags).isdisjoint(api.tags))
            and user_type in api.user_types
            and self.can_use(
                api=api,
                agent=agent,
            )
        ]

    def can_use(self, api: APIDTO, agent: str) -> bool:
        credential = self.agents.get(agent)
        return (
            credential is not None
            and api.agent_access.is_tool
            and agent not in api.agent_access.blocked
            and credential.access.can(api.agent_access.action)
            and not credential.tags.isdisjoint(api.tags)
        )

    @property
    def entity(self) -> str:
        return "AgentToolUtility"
