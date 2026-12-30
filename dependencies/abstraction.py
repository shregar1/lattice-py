import inspect
from abc import abstractmethod
from typing import Any

from abstractions.dependency import DependencyLayer, constructor_signature


class IDependency(DependencyLayer):
    """Expose constructor Depends to FastAPI, including async and yielding overrides."""

    @abstractmethod
    def factory(self) -> Any:
        pass

    @property
    def __signature__(self) -> inspect.Signature:
        return constructor_signature(self.factory().get_class(self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> Any:
        return self.factory().get_instance(self.key, *args, **kwargs)

    def __eq__(self, other: object) -> bool:
        return type(self) is type(other) and self.key == other.key

    def __hash__(self) -> int:
        return hash((type(self), self.key))

    @property
    def entity(self) -> str:
        return self.key
