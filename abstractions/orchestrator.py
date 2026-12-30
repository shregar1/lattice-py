"""Provide common behavior for the orchestrator layer.

Import OrchestratorLayer from abstractions.orchestrator.

Class:
    OrchestratorLayer: Provide common behavior for the orchestrator layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.orchestrator import OrchestratorLayer
    >>> from inspect import signature
    >>> 'request' in signature(OrchestratorLayer.execute).parameters
    True
"""

from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class OrchestratorLayer(ILayer, ABC):
    """Provide common behavior for the orchestrator layer.

    Attributes:
        None.

    Methods:
        execute(request) (DTOLayer): Run the orchestrator layer operation.

    Example:
        >>> from abstractions.orchestrator import OrchestratorLayer
        >>> from inspect import signature
        >>> 'request' in signature(OrchestratorLayer.execute).parameters
        True
    """

    @abstractmethod
    async def execute(self, request: DTOLayer) -> DTOLayer:
        """Run the orchestrator layer operation.

        Args:
            request (DTOLayer): Incoming request and its scoped state.

        Returns:
            DTOLayer: Outcome of the orchestrator layer operation.

        Raises:
            None.
        """
