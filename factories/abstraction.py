"""Define the common interface for factories.

Extend IFactory when adding implementations to factories.

Class:
    IFactory: Define the shared factory contract.

Method:
    None.

Var:
    T (TypeVar): Named value for t.

Example:
    >>> from factories.abstraction import IFactory
    >>> callable(IFactory.registry)
    True
"""

import inspect
from abc import abstractmethod
from functools import cache
from typing import Any, TypeVar

from abstractions.dependency import resolve_constructor_dependencies
from abstractions.factory import FactoryLayer

T = TypeVar("T")


class IFactory(FactoryLayer[T]):
    # What this factory can build, by its name in constants/layer:
    # RepositoryFactory().get_instance(Repository.BLACKLIST).
    """Define the shared factory contract.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to I implementations.
        options() (dict[str, type[Any]]): Index registered implementations by normalized provider key.
        get_class(key) (type[Any]): Look up the implementation type registered for the supplied key.
        get_instance(key, *args, **kwargs) (T): Construct the registered implementation with the resolved dependencies.

    Example:
        >>> from factories.abstraction import IFactory
        >>> callable(IFactory.registry)
        True
    """

    @abstractmethod
    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to I implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """

    @classmethod
    @cache
    def options(cls) -> dict[str, type[Any]]:
        """Index registered implementations by normalized provider key.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Options result for IFactory.

        Raises:
            None.
        """
        return {name.lower(): option for name, option in cls().registry().items()}

    def get_class(self, key: str) -> type[Any]:
        """Look up the implementation type registered for the supplied key.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            type[Any]: Registered implementation type.

        Raises:
            ValueError: Self.entity has no 'key'. Use one of: names.
        """
        option = self.options().get(key.strip().lower())
        if option is None:
            names = ", ".join(sorted(self.registry())) or "none yet"
            raise ValueError(f"{self.entity} has no '{key}'. Use one of: {names}")
        return option

    # What the constructor asks for with Depends is built here, unless the caller passes it.
    def get_instance(self, key: str, *args: Any, **kwargs: Any) -> T:
        """Construct the registered implementation with the resolved dependencies.

        Args:
            key (str): Lookup key for the requested entry.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            T: New instance of the registered implementation.

        Raises:
            None.
        """
        option = self.get_class(key)
        if inspect.isclass(option):
            kwargs.update(resolve_constructor_dependencies(option, given=tuple(kwargs)))
        return option(*args, **kwargs)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
