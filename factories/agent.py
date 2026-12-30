"""Select and construct agent implementations.

Import AgentFactory from factories.agent. Resolve registered implementations through the corresponding dependency.

Class:
    AgentFactory: Select and construct agent implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.agent import AgentFactory
    >>> callable(AgentFactory.registry)
    True
"""

from typing import Any

from abstractions.agent import AgentLayer
from factories.abstraction import IFactory


class AgentFactory(IFactory[AgentLayer]):
    # Add each agent here under its name in constants/layer/agent.py.
    """Select and construct agent implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to agent implementations.

    Example:
        >>> from factories.agent import AgentFactory
        >>> callable(AgentFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to agent implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {}
