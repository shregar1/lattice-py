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
    @abstractmethod
    def registry(self) -> dict[str, type[Any]]:
        pass

    @classmethod
    @cache
    def options(cls) -> dict[str, type[Any]]:
        return {name.lower(): option for name, option in cls().registry().items()}

    def get_class(self, key: str) -> type[Any]:
        option = self.options().get(key.strip().lower())
        if option is None:
            names = ", ".join(sorted(self.registry())) or "none yet"
            raise ValueError(f"{self.entity} has no '{key}'. Use one of: {names}")
        return option

    # What the constructor asks for with Depends is built here, unless the caller passes it.
    def get_instance(self, key: str, *args: Any, **kwargs: Any) -> T:
        option = self.get_class(key)
        if inspect.isclass(option):
            kwargs.update(resolve_constructor_dependencies(option, given=tuple(kwargs)))
        return option(*args, **kwargs)

    @property
    def entity(self) -> str:
        return type(self).__name__
