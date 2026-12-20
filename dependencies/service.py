from typing import Any

from abstractions.service import ServiceLayer
from dependencies.abstraction import IDependency


class ServiceDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ServiceDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((ServiceDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> ServiceLayer:
        # Imported here because the classes this factory builds import this file.
        from factories.service import ServiceFactory

        try:
            return ServiceFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
