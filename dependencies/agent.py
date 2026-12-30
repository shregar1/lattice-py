from typing import Any

from dependencies.abstraction import IDependency


class AgentDependency(IDependency):
    def factory(self) -> Any:
        from factories.agent import AgentFactory

        return AgentFactory()
