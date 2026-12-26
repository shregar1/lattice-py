from typing import Any

from dependencies.abstraction import IDependency


class OrchestratorDependency(IDependency):
    def factory(self) -> Any:
        from factories.orchestrator import OrchestratorFactory

        return OrchestratorFactory()
