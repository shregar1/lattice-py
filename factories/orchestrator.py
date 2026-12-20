from typing import Any

from abstractions.orchestrator import OrchestratorLayer
from factories.abstraction import IFactory


class OrchestratorFactory(IFactory[OrchestratorLayer]):
    # Add each orchestrator here under its name in constants/layer/orchestrator.py.
    def registry(self) -> dict[str, type[Any]]:
        return {}
