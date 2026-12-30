"""Resolve middleware providers for dependency injection.

Import MiddlewareDependency from dependencies.middleware. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    MiddlewareDependency: Resolve middleware providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.middleware import MiddlewareDependency
    >>> callable(MiddlewareDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class MiddlewareDependency(IDependency):
    """Resolve middleware providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for middleware providers.

    Example:
        >>> from dependencies.middleware import MiddlewareDependency
        >>> callable(MiddlewareDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for middleware providers.

        Args:
            None.

        Returns:
            Any: Factory result for MiddlewareDependency.

        Raises:
            None.
        """
        from factories.middleware import MiddlewareFactory

        return MiddlewareFactory()
