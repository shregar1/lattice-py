"""Configure agent behavior.

Import AgentConfiguration from configurations.auth.agent.

Class:
    AgentConfiguration: Configure agent behavior.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.auth.agent import AgentConfiguration
    >>> callable(AgentConfiguration.load)
    True
"""

from typing import Any

from configurations.auth.abstraction import IAuthConfiguration
from configurations.store import config_store
from constants.config.auth import AgentConfig
from constants.layer.configuration import Configuration
from dependencies.dto import dto_type
from dtos.configuration.auth.agent import AgentConfigurationDTO


class AgentConfiguration(IAuthConfiguration):
    """Configure agent behavior.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        load() (AgentConfigurationDTO): Load agent configuration.
        validate(config) (AgentConfigurationDTO): Validate agent configuration.

    Example:
        >>> from configurations.auth.agent import AgentConfiguration
        >>> callable(AgentConfiguration.load)
        True
    """

    def __init__(
        self,
        *args: Any,
        config_type: str = AgentConfig.CONFIG_TYPE,
        **kwargs: Any,
    ) -> None:
        """Initialize AgentConfiguration with args, config_type, kwargs.

        Args:
            args (Any): Additional positional arguments.
            config_type (str): Config type.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(config_type, *args, **kwargs)

    # Without this config there are no agents, and every agent call is refused.
    def load(self) -> AgentConfigurationDTO:
        """Load agent configuration.

        Args:
            None.

        Returns:
            AgentConfigurationDTO: Load result for AgentConfiguration.

        Raises:
            None.
        """
        return self.validate(config_store.read(self.config_type, default={}))

    def validate(self, config: dict[str, Any]) -> AgentConfigurationDTO:
        """Validate agent configuration.

        Args:
            config (dict[str, Any]): Settings used to initialize the component.

        Returns:
            AgentConfigurationDTO: Validate result for AgentConfiguration.

        Raises:
            None.
        """
        return dto_type(AgentConfigurationDTO).model_validate(config)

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
        return Configuration.AGENT
