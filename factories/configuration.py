from typing import Any

from abstractions.configuration import ConfigurationLayer
from configurations.auth.agent import AgentConfiguration
from constants.layer.configuration import Configuration
from factories.abstraction import IFactory


class ConfigurationFactory(IFactory[ConfigurationLayer]):
    # Add each configuration here under its name in constants/layer/configuration.py.
    def registry(self) -> dict[str, type[Any]]:
        return {
            Configuration.AGENT: AgentConfiguration,
        }
