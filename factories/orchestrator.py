from typing import Any

from abstractions.orchestrator import OrchestratorLayer
from constants.layer.orchestrator import Orchestrator
from factories.abstraction import IFactory
from orchestrator.api.v1.metadata import MetadataOrchestrator
from orchestrator.api.v1.upload import UploadOrchestrator


class OrchestratorFactory(IFactory[OrchestratorLayer]):
    # Add each orchestrator here under its name in constants/layer/orchestrator.py.
    def registry(self) -> dict[str, type[Any]]:
        return {Orchestrator.UPLOAD: UploadOrchestrator, Orchestrator.METADATA: MetadataOrchestrator}
