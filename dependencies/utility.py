from typing import Any

from abstractions.utility import UtilityLayer
from dependencies.abstraction import IDependency
from factories.utility import UtilityFactory


class UtilityDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, UtilityDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((UtilityDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> UtilityLayer:
        try:
            return UtilityFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
