"""Define the supported values for agent config.

Import AgentConfig from constants.config.auth.agent.

Class:
    AgentConfig: Define the supported values for agent config.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.config.auth.agent import AgentConfig
    >>> hasattr(AgentConfig, "CONFIG_TYPE")
    True
"""

from typing import Final

from constants.config.auth.abstraction import IAuthConfigurationConstant


class AgentConfig(IAuthConfigurationConstant):
    """Define the supported values for agent config.

    Attributes:
        CONFIG_TYPE (Final[str]): Named value for config type.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.config.auth.agent import AgentConfig
        >>> hasattr(AgentConfig, "CONFIG_TYPE")
        True
    """

    CONFIG_TYPE: Final[str] = "auth_agent"

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "AgentConfig"
