from abc import abstractmethod
from typing import Any, TypeVar

from abstractions.factory import FactoryLayer

T = TypeVar("T")


class IFactory(FactoryLayer[T]):
    # The classes this factory can build, by the name used to ask for them.
    @abstractmethod
    def registry(self) -> dict[str, type[Any]]:
        pass

    def get_instance(self, key: str, *args: Any, **kwargs: Any) -> T:
        options = {name.lower(): option for name, option in self.registry().items()}
        option = options.get(key.strip().lower())
        if option is None:
            names = ", ".join(sorted(self.registry())) or "none yet"
            raise ValueError(f"{self.entity} has no '{key}'. Use one of: {names}")
        return option(*args, **kwargs)

    @property
    def entity(self) -> str:
        return type(self).__name__
