"""Resolve service providers for dependency injection.

Import ServiceDependency from dependencies.service. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    ServiceDependency: Resolve service providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.service import ServiceDependency
    >>> callable(ServiceDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class ServiceDependency(IDependency):
    """Resolve service providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for service providers.

    Example:
        >>> from dependencies.service import ServiceDependency
        >>> callable(ServiceDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for service providers.

        Args:
            None.

        Returns:
            Any: Factory result for ServiceDependency.

        Raises:
            None.
        """
        from factories.service import ServiceFactory

        return ServiceFactory()
