"""Resolve orchestrator providers for dependency injection.

Import OrchestratorDependency from dependencies.orchestrator. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    OrchestratorDependency: Resolve orchestrator providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.orchestrator import OrchestratorDependency
    >>> callable(OrchestratorDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class OrchestratorDependency(IDependency):
    """Resolve orchestrator providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for orchestrator providers.

    Example:
        >>> from dependencies.orchestrator import OrchestratorDependency
        >>> callable(OrchestratorDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for orchestrator providers.

        Args:
            None.

        Returns:
            Any: Factory result for OrchestratorDependency.

        Raises:
            None.
        """
        from factories.orchestrator import OrchestratorFactory

        return OrchestratorFactory()
