import inspect
from abc import abstractmethod
from collections.abc import Collection, Mapping, MutableMapping
from contextvars import ContextVar
from functools import cache
from typing import Any, NamedTuple

from fastapi import params

from abstractions.abstraction import ILayer


class DependencyLayer(ILayer):
    def __init__(self, key: str) -> None:
        super().__init__()
        self.key = key

    async def __call__(self, **resolved: Any) -> Any:
        return self.resolve(**resolved)

    @abstractmethod
    def __eq__(self, other: object) -> bool:
        pass

    @abstractmethod
    def __hash__(self) -> int:
        pass

    @abstractmethod
    def resolve(self, *args: Any, **kwargs: Any) -> Any:
        pass

    @property
    @abstractmethod
    def entity(self) -> str:
        pass


class Scope(NamedTuple):
    cache: MutableMapping[Any, Any] | None = None
    overrides: Mapping[Any, Any] | None = None


# Synchronous scripts can share an explicit factory scope. HTTP requests use FastAPI’s graph.
_EMPTY = Scope()
_scope: ContextVar[Scope] = ContextVar("dependency_scope", default=_EMPTY)


def resolve_dependency(
    dependency: Any,
    *,
    cache: MutableMapping[Any, Any] | None = None,
    overrides: Mapping[Any, Any] | None = None,
) -> Any:
    if cache is None and overrides is None:
        return _resolve(dependency)
    token = _scope.set(Scope(cache, overrides))
    try:
        return _resolve(dependency)
    finally:
        _scope.reset(token)


def resolve_constructor_dependencies(target: type, given: Collection[str] = ()) -> dict[str, Any]:
    return {
        name: resolve_dependency(dependency.dependency)
        for name, dependency in _constructor(target).items()
        if name not in given
    }


def _resolve(dependency: Any) -> Any:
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
    return inspect.Signature(
        inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, default=marker)
        for name, marker in _constructor(target).items()
    )
