from typing import Any

from abstractions.model import ModelLayer
from dependencies.abstraction import IDependency
from factories.model import ModelFactory


class ModelDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ModelDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((ModelDependency, self.key))

    # A repository needs the model class itself, not a row of it.
    def resolve(self, *args: Any, **kwargs: Any) -> type[ModelLayer]:
        try:
            return ModelFactory().get_class(self.key)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
