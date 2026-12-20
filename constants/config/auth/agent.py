from typing import Final

from constants.config.auth.abstraction import IAuthConfigurationConstant


class AgentConfig(IAuthConfigurationConstant):
    CONFIG_TYPE: Final[str] = "auth_agent"

    @property
    def entity(self) -> str:
        return "AgentConfig"
