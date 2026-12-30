"""Provide common behavior for the factory layer.

Import FactoryLayer, T from abstractions.factory.

Class:
    FactoryLayer: Provide common behavior for the factory layer.

Method:
    None.

Var:
    T (TypeVar): Named value for t.

Example:
    >>> from abstractions.factory import FactoryLayer
    >>> callable(FactoryLayer.registry)
    True
"""

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from abstractions.abstraction import ILayer

T = TypeVar("T")


class FactoryLayer(ILayer, ABC, Generic[T]):
    """Provide common behavior for the factory layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to factory layer implementations.
        get_instance(key, *args, **kwargs) (T): Construct the registered implementation with the resolved dependencies.

    Example:
        >>> from abstractions.factory import FactoryLayer
        >>> callable(FactoryLayer.registry)
        True
    """

    @abstractmethod
    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to factory layer implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """

    @abstractmethod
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

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
