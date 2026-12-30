"""Select and construct orchestrator implementations.

Import OrchestratorFactory from factories.orchestrator. Resolve registered implementations through the corresponding dependency.

Class:
    OrchestratorFactory: Select and construct orchestrator implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.orchestrator import OrchestratorFactory
    >>> callable(OrchestratorFactory.registry)
    True
"""

from typing import Any

from abstractions.orchestrator import OrchestratorLayer
from constants.layer.orchestrator import Orchestrator
from factories.abstraction import IFactory
from orchestrator.api.v1.metadata import MetadataOrchestrator
from orchestrator.api.v1.upload import UploadOrchestrator
from orchestrator.readiness import ReadinessOrchestrator


class OrchestratorFactory(IFactory[OrchestratorLayer]):
    # Add each orchestrator here under its name in constants/layer/orchestrator.py.
    """Select and construct orchestrator implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to orchestrator implementations.

    Example:
        >>> from factories.orchestrator import OrchestratorFactory
        >>> callable(OrchestratorFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to orchestrator implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Orchestrator.READINESS: ReadinessOrchestrator,
            Orchestrator.UPLOAD: UploadOrchestrator,
            Orchestrator.METADATA: MetadataOrchestrator,
        }
