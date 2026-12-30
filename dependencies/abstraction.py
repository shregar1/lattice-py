"""Define the common interface for dependencies.

Extend IDependency when adding implementations to dependencies.

Class:
    IDependency: Expose constructor Depends to FastAPI, including async and yielding overrides.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.abstraction import IDependency
    >>> callable(IDependency.factory)
    True
"""

import inspect
from abc import abstractmethod
from typing import Any

from abstractions.dependency import DependencyLayer, constructor_signature


class IDependency(DependencyLayer):
    """Expose constructor Depends to FastAPI, including async and yielding overrides.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        factory() (Any): Select the factory for I providers.
        get_class() (type[Any]): Look up the implementation type registered for the supplied key.
        resolve(*args, **kwargs) (Any): Resolve the requested I binding.

    Example:
        >>> from dependencies.abstraction import IDependency
        >>> callable(IDependency.factory)
        True
    """

    @abstractmethod
    def factory(self) -> Any:
        """Select the factory for I providers.

        Args:
            None.

        Returns:
            Any: Factory result for IDependency.

        Raises:
            None.
        """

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
        return constructor_signature(self.factory().get_class(self.key))

    def get_class(self) -> type[Any]:
        """Look up the implementation type registered for the supplied key.

        Args:
            None.

        Returns:
            type[Any]: Registered implementation type.

        Raises:
            None.
        """
        return self.factory().get_class(self.key)

    def resolve(self, *args: Any, **kwargs: Any) -> Any:
        """Resolve the requested I binding.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            Any: Value selected by the dependency provider.

        Raises:
            None.
        """
        return self.factory().get_instance(self.key, *args, **kwargs)

    def __eq__(self, other: object) -> bool:
        """Compare instances for equality.

        Args:
            other (object): Other.

        Returns:
            bool: Whether both instances compare equal.

        Raises:
            None.
        """
        return type(self) is type(other) and self.key == other.key

    def __hash__(self) -> int:
        """Return the hash used for mapping and set membership.

        Args:
            None.

        Returns:
            int: Hash of the identity fields.

        Raises:
            None.
        """
        return hash((type(self), self.key))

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
        return self.key
