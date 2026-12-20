from typing import Any

from abstractions.middleware import MiddlewareLayer
from dependencies.abstraction import IDependency
from factories.middleware import MiddlewareFactory


class MiddlewareDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, MiddlewareDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((MiddlewareDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> MiddlewareLayer:
        try:
            return MiddlewareFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
