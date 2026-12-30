"""Define dependency abstractions types.

Import DependencyLayer, Scope, dependency_scope from abstractions.dependency.

Class:
    DependencyLayer: Provide common behavior for the dependency layer.
    Scope: Define scope behavior for NamedTuple.

Method:
    dependency_scope(overrides) (Iterator[None]): Install a scoped provider cache and restore the previous scope on exit.
    resolve_dependency(dependency, *, cache=None, overrides=None) (Any): Look up a provider override and reuse its value within the current scope.
    resolve_constructor_dependencies(target, given=...) (dict[str, Any]): Resolve constructor providers for arguments the caller has not supplied.
    constructor_signature(target) (inspect.Signature): Describe the constructor dependencies visible to FastAPI.

Var:
    None.

Example:
    >>> from abstractions.dependency import DependencyLayer
    >>> from inspect import signature
    >>> 'args' in signature(DependencyLayer.resolve).parameters
    True
"""

import inspect
from abc import abstractmethod
from collections.abc import Collection, Mapping, MutableMapping
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from functools import cache
from typing import Any, NamedTuple

from fastapi import params

from abstractions.abstraction import ILayer


class DependencyLayer(ILayer):
    """Provide common behavior for the dependency layer.

    Attributes:
        key (str): Lookup key for the requested entry.
        entity (str): Name used to identify the component within its layer.

    Methods:
        resolve(*args, **kwargs) (Any): Resolve the requested dependency layer binding.

    Example:
        >>> from abstractions.dependency import DependencyLayer
        >>> from inspect import signature
        >>> 'args' in signature(DependencyLayer.resolve).parameters
        True
    """

    def __init__(self, key: str) -> None:
        """Initialize DependencyLayer with key.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.key = key

    async def __call__(self, **resolved: Any) -> Any:
        """Invoke DependencyLayer with the supplied arguments.

        Args:
            resolved (Any): Resolved.

        Returns:
            Any: Value produced by invoking DependencyLayer.

        Raises:
            None.
        """
        return self.resolve(**resolved)

    @abstractmethod
    def __eq__(self, other: object) -> bool:
        """Compare instances for equality.

        Args:
            other (object): Other.

        Returns:
            bool: Whether both instances compare equal.

        Raises:
            None.
        """

    @abstractmethod
    def __hash__(self) -> int:
        """Return the hash used for mapping and set membership.

        Args:
            None.

        Returns:
            int: Hash of the identity fields.

        Raises:
            None.
        """

    @abstractmethod
    def resolve(self, *args: Any, **kwargs: Any) -> Any:
        """Resolve the requested dependency layer binding.

        Args:
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            Any: Value selected by the dependency provider.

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


class Scope(NamedTuple):
    """Define scope behavior for NamedTuple.

    Attributes:
        cache (MutableMapping[Any, Any] | None): Previously resolved values available for reuse.
        overrides (Mapping[Any, Any] | None): Explicit replacements for the default providers.

    Methods:
        None.

    Example:
        >>> from abstractions.dependency import Scope
        >>> Scope.__name__
        'Scope'
    """

    cache: MutableMapping[Any, Any] | None = None
    overrides: Mapping[Any, Any] | None = None


# Synchronous scripts can share an explicit factory scope. HTTP requests use FastAPI’s graph.
_EMPTY = Scope()
_scope: ContextVar[Scope] = ContextVar("dependency_scope", default=_EMPTY)


@contextmanager
def dependency_scope(overrides: Mapping[Any, Any]) -> Iterator[None]:
    """Install a scoped provider cache and restore the previous scope on exit.

    Args:
        overrides (Mapping[Any, Any]): Explicit replacements for the default providers.

    Returns:
        Iterator[None]: Values yielded during dependency scope.

    Raises:
        None.
    """
    token = _scope.set(Scope({}, overrides))
    try:
        yield
    finally:
        _scope.reset(token)


def resolve_dependency(
    dependency: Any,
    *,
    cache: MutableMapping[Any, Any] | None = None,
    overrides: Mapping[Any, Any] | None = None,
) -> Any:
    """Look up a provider override and reuse its value within the current scope.

    Args:
        dependency (Any): Provider to resolve in the current scope.
        cache (MutableMapping[Any, Any] | None): Previously resolved values available for reuse.
        overrides (Mapping[Any, Any] | None): Explicit replacements for the default providers.

    Returns:
        Any: Resolve dependency result.

    Raises:
        None.
    """
    if cache is None and overrides is None:
        return _resolve(dependency)
    token = _scope.set(Scope(cache, overrides))
    try:
        return _resolve(dependency)
    finally:
        _scope.reset(token)


def resolve_constructor_dependencies(target: type, given: Collection[str] = ()) -> dict[str, Any]:
    """Resolve constructor providers for arguments the caller has not supplied.

    Args:
        target (type): Target.
        given (Collection[str]): Given.

    Returns:
        dict[str, Any]: Resolve constructor dependencies result.

    Raises:
        None.
    """
    return {
        name: resolve_dependency(dependency.dependency)
        for name, dependency in _constructor(target).items()
        if name not in given
    }


def _resolve(dependency: Any) -> Any:
    """Look up a provider override and reuse its value within the current scope.

    Args:
        dependency (Any): Provider to resolve in the current scope.

    Returns:
        Any: Resolve result.

    Raises:
        TypeError: An async dependency requires a FastAPI request or an explicit constructor argument.
    """
    cache, overrides = _scope.get()
    if cache is not None and dependency in cache:
        return cache[dependency]
    target = (overrides or {}).get(dependency, dependency)
    resolver = getattr(target, "resolve", None)
    value = resolver() if resolver is not None else target()
    if inspect.isawaitable(value) or inspect.isasyncgen(value):
        if inspect.iscoroutine(value):
            value.close()
        raise TypeError("An async dependency requires a FastAPI request or an explicit constructor argument")
    if cache is not None:
        cache[dependency] = value
    return value


# A class that hands its keyword arguments on also needs what its base classes ask for.
@cache
def _constructor(target: type) -> dict[str, Any]:
    """Return constructor.

    Args:
        target (type): Target.

    Returns:
        dict[str, Any]: Dependencies returned to the caller.

    Raises:
        None.
    """
    dependencies: dict[str, Any] = {}
    named: set[str] = set()
    for base in target.__mro__:
        initializer = vars(base).get("__init__")
        if initializer is None:
            continue
        parameters = inspect.signature(initializer).parameters
        for name, parameter in parameters.items():
            if isinstance(parameter.default, params.Depends) and name not in named:
                dependencies[name] = parameter.default
        named.update(parameters)
        if not any(item.kind is item.VAR_KEYWORD for item in parameters.values()):
            break
    return dependencies


def constructor_signature(target: type) -> inspect.Signature:
    """Describe the constructor dependencies visible to FastAPI.

    Args:
        target (type): Target.

    Returns:
        inspect.Signature: Constructor signature result.

    Raises:
        None.
    """
    return inspect.Signature(
        inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, default=marker)
        for name, marker in _constructor(target).items()
    )
