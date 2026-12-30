"""Resolve agent providers for dependency injection.

Import AgentDependency from dependencies.agent. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    AgentDependency: Resolve agent providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.agent import AgentDependency
    >>> callable(AgentDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class AgentDependency(IDependency):
    """Resolve agent providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for agent providers.

    Example:
        >>> from dependencies.agent import AgentDependency
        >>> callable(AgentDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for agent providers.

        Args:
            None.

        Returns:
            Any: Factory result for AgentDependency.

        Raises:
            None.
        """
        from factories.agent import AgentFactory

        return AgentFactory()
