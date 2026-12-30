"""Select and construct configuration implementations.

Import ConfigurationFactory from factories.configuration. Resolve registered implementations through the corresponding dependency.

Class:
    ConfigurationFactory: Select and construct configuration implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.configuration import ConfigurationFactory
    >>> callable(ConfigurationFactory.registry)
    True
"""

from typing import Any

from abstractions.configuration import ConfigurationLayer
from configurations.auth.agent import AgentConfiguration
from constants.layer.configuration import Configuration
from factories.abstraction import IFactory


class ConfigurationFactory(IFactory[ConfigurationLayer]):
    # Add each configuration here under its name in constants/layer/configuration.py.
    """Select and construct configuration implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to configuration implementations.

    Example:
        >>> from factories.configuration import ConfigurationFactory
        >>> callable(ConfigurationFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to configuration implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Configuration.AGENT: AgentConfiguration,
        }
