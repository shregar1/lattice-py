"""Resolve model providers for dependency injection.

Import ModelDependency from dependencies.model. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    ModelDependency: Resolve model providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.model import ModelDependency
    >>> callable(ModelDependency.factory)
    True
"""

import inspect
from typing import Any

from dependencies.abstraction import IDependency


class ModelDependency(IDependency):
    """Resolve model providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for model providers.
        resolve(*args, **kwargs) (type): Resolve the requested model binding.

    Example:
        >>> from dependencies.model import ModelDependency
        >>> callable(ModelDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for model providers.

        Args:
            None.

        Returns:
            Any: Factory result for ModelDependency.

        Raises:
            None.
        """
        from factories.model import ModelFactory

        return ModelFactory()

    @property
    def __signature__(self) -> inspect.Signature:
        """Expose the parameters FastAPI should resolve for this provider.

        Args:
            None.

        Returns:
            inspect.Signature: Parameters exposed to the dependency resolver.

        Raises:
            None.
        """
        return inspect.Signature()

    def resolve(self, *args: Any, **kwargs: Any) -> type:
        """Resolve the requested model binding.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            type: Value selected by the dependency provider.

        Raises:
            None.
        """
        return self.factory().get_class(self.key)
