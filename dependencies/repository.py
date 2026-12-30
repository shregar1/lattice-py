"""Resolve repository providers for dependency injection.

Import RepositoryDependency from dependencies.repository. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    RepositoryDependency: Resolve repository providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.repository import RepositoryDependency
    >>> callable(RepositoryDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class RepositoryDependency(IDependency):
    """Resolve repository providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for repository providers.

    Example:
        >>> from dependencies.repository import RepositoryDependency
        >>> callable(RepositoryDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for repository providers.

        Args:
            None.

        Returns:
            Any: Factory result for RepositoryDependency.

        Raises:
            None.
        """
        from factories.repository import RepositoryFactory

        return RepositoryFactory()
