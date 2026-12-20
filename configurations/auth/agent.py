from typing import Any

from configurations.auth.abstraction import IAuthConfiguration
from configurations.store import config_store
from constants.config.auth import AgentConfig
from constants.layer.configuration import Configuration
from dtos.configuration.auth.agent import AgentConfigurationDTO


class AgentConfiguration(IAuthConfiguration):
    def __init__(
        self,
        *args: Any,
        config_type: str = AgentConfig.CONFIG_TYPE,
        **kwargs: Any,
    ) -> None:
        super().__init__(config_type, *args, **kwargs)

    # Without this config there are no agents, and every agent call is refused.
    def load(self) -> AgentConfigurationDTO:
        return self.validate(config_store.read(self.config_type, default={}))

    def validate(self, config: dict[str, Any]) -> AgentConfigurationDTO:
        return AgentConfigurationDTO.model_validate(config)

    @property
    def entity(self) -> str:
        return Configuration.AGENT
