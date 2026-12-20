from typing import Any

from abstractions.agent import AgentLayer
from dependencies.abstraction import IDependency


class AgentDependency(IDependency):
    def __init__(self, key: str) -> None:
        super().__init__(key=key)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, AgentDependency) and other.key == self.key

    def __hash__(self) -> int:
        return hash((AgentDependency, self.key))

    def resolve(self, *args: Any, **kwargs: Any) -> AgentLayer:
        # Imported here because the classes this factory builds import this file.
        from factories.agent import AgentFactory

        try:
            return AgentFactory().get_instance(self.key, *args, **kwargs)

        except Exception as exc:
            self.logger.error("Failed to resolve dependency {}: {}", self.key, exc)
            raise

    @property
    def entity(self) -> str:
        return self.key
