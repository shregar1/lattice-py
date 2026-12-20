from typing import Any

from abstractions.orchestrator import OrchestratorLayer
from dependencies.abstraction import IDependency


class OrchestratorDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, OrchestratorDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((OrchestratorDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> OrchestratorLayer:
        # Imported here because the classes this factory builds import this file.
        from factories.orchestrator import OrchestratorFactory

        try:
            return OrchestratorFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
