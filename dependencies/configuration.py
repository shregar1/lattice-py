"""Resolve configuration providers for dependency injection.

Import ConfigurationDependency from dependencies.configuration. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    ConfigurationDependency: Resolve configuration providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.configuration import ConfigurationDependency
    >>> callable(ConfigurationDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class ConfigurationDependency(IDependency):
    """Resolve configuration providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for configuration providers.

    Example:
        >>> from dependencies.configuration import ConfigurationDependency
        >>> callable(ConfigurationDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for configuration providers.

        Args:
            None.

        Returns:
            Any: Factory result for ConfigurationDependency.

        Raises:
            None.
        """
        from factories.configuration import ConfigurationFactory

        return ConfigurationFactory()
