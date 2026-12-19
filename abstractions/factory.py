from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from abstractions.abstraction import ILayer

T = TypeVar("T")


class FactoryLayer(ILayer, ABC, Generic[T]):
    @abstractmethod
    def registry(self) -> dict[str, type[Any]]:
        pass

    @abstractmethod
    def get_instance(self, key: str, *args: Any, **kwargs: Any) -> T:
        pass

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
