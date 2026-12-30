"""Resolve utility providers for dependency injection.

Import UtilityDependency from dependencies.utility. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    UtilityDependency: Resolve utility providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.utility import UtilityDependency
    >>> callable(UtilityDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class UtilityDependency(IDependency):
    """Resolve utility providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for utility providers.

    Example:
        >>> from dependencies.utility import UtilityDependency
        >>> callable(UtilityDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for utility providers.

        Args:
            None.

        Returns:
            Any: Factory result for UtilityDependency.

        Raises:
            None.
        """
        from factories.utility import UtilityFactory

        return UtilityFactory()
