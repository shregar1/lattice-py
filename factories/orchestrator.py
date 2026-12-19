from typing import Any

from factories.abstraction import IFactory
from orchestrator import IOrchestrator


class OrchestratorFactory(IFactory[IOrchestrator]):
    # Add each orchestrator here under the name used to ask for it.
    def registry(self) -> dict[str, type[Any]]:
        return {}
