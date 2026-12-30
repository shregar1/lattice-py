"""Resolve DTO providers for dependency injection.

Import DTODependency, dto_type, T from dependencies.dto. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    DTODependency: Resolve DTO providers for dependency injection.

Method:
    dto_type(schema) (type[T]): Resolve a schema per scope, leaving payload construction to its consumer.

Var:
    T (TypeVar): Named value for t.

Example:
    >>> from dependencies.dto import DTODependency
    >>> callable(DTODependency.factory)
    True
"""

import inspect
from typing import Any, TypeVar

from abstractions.dependency import resolve_dependency
from abstractions.dto import DTOLayer
from dependencies.abstraction import IDependency
from factories.dto import DTOFactory

T = TypeVar("T", bound=DTOLayer)


class DTODependency(IDependency):
    """Resolve DTO providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (DTOFactory): Select the factory for DTO providers.
        resolve(*args, **kwargs) (type[Any]): Resolve the requested DTO binding.

    Example:
        >>> from dependencies.dto import DTODependency
        >>> callable(DTODependency.factory)
        True
    """

    def factory(self) -> DTOFactory:
        """Select the factory for DTO providers.

        Args:
            None.

        Returns:
            DTOFactory: Factory result for DTODependency.

        Raises:
            None.
        """
        return DTOFactory()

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

    def resolve(self, *args: Any, **kwargs: Any) -> type[Any]:
        """Resolve the requested DTO binding.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            type[Any]: Value selected by the dependency provider.

        Raises:
            None.
        """
        return self.get_class()


def dto_type(schema: type[T]) -> type[T]:
    """Resolve a schema per scope, leaving payload construction to its consumer.

    Args:
        schema (type[T]): Expected structure of the data.

    Returns:
        type[T]: Dto type result.

    Raises:
        None.
    """
    return resolve_dependency(DTODependency(schema.__name__))
