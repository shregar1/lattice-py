from typing import Any

from abstractions.configuration import ConfigurationLayer
from dependencies.abstraction import IDependency
from factories.configuration import ConfigurationFactory


class ConfigurationDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ConfigurationDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((ConfigurationDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> ConfigurationLayer:
        try:
            return ConfigurationFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
