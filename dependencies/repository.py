from typing import Any

from abstractions.repository import RepositoryLayer
from dependencies.abstraction import IDependency
from factories.repository import RepositoryFactory


class RepositoryDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, RepositoryDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((RepositoryDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> RepositoryLayer:
        try:
            return RepositoryFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
