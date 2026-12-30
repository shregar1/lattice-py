"""Resolve exception providers for dependency injection.

Import ExceptionDependency from dependencies.exception. Use the provider in a dependency declaration to allow request-level overrides.

Class:
    ExceptionDependency: Resolve exception providers for dependency injection.

Method:
    None.

Var:
    None.

Example:
    >>> from dependencies.exception import ExceptionDependency
    >>> callable(ExceptionDependency.factory)
    True
"""

from typing import Any

from dependencies.abstraction import IDependency


class ExceptionDependency(IDependency):
    """Resolve exception providers for dependency injection.

    Attributes:
        None.

    Methods:
        factory() (Any): Select the factory for exception providers.
        create(error, *args, **kwargs) (Exception): Construct a fresh exception through the registered exception factory.

    Example:
        >>> from dependencies.exception import ExceptionDependency
        >>> callable(ExceptionDependency.factory)
        True
    """

    def factory(self) -> Any:
        """Select the factory for exception providers.

        Args:
            None.

        Returns:
            Any: Factory result for ExceptionDependency.

        Raises:
            None.
        """
        from factories.exception import ExceptionFactory

        return ExceptionFactory()

    @staticmethod
    def create(error: type[Exception], *args: Any, **kwargs: Any) -> Exception:
        """Construct a fresh exception through the registered exception factory.

        Args:
            error (type[Exception]): Failure to report or translate.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            Exception: Create result for ExceptionDependency.

        Raises:
            None.
        """
        from factories.exception import ExceptionFactory

        return ExceptionFactory.create(error, *args, **kwargs)
