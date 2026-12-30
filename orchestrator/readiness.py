"""Coordinate the services needed for readiness.

Import ReadinessOrchestrator from orchestrator.readiness.

Class:
    ReadinessOrchestrator: Coordinate the services needed for readiness.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.readiness import ReadinessOrchestrator
    >>> callable(ReadinessOrchestrator.execute)
    True
"""

import asyncio

from orchestrator.abstraction import IOrchestrator
from services.readiness import ReadinessService
from startup import logger


class ReadinessOrchestrator(IOrchestrator):
    """Coordinate the services needed for readiness.

    Attributes:
        service (ReadinessService): Service responsible for the underlying business operation.

    Methods:
        execute() (bool): Run the readiness operation.

    Example:
        >>> from orchestrator.readiness import ReadinessOrchestrator
        >>> callable(ReadinessOrchestrator.execute)
        True
    """

    def __init__(self, service: ReadinessService) -> None:
        """Initialize ReadinessOrchestrator with service.

        Args:
            service (ReadinessService): Service responsible for the underlying business operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.service = service

    async def execute(self) -> bool:
        """Run the readiness operation.

        Args:
            None.

        Returns:
            bool: Outcome of the readiness orchestrator operation.

        Raises:
            None.
        """
        try:
            async with asyncio.timeout(3):
                return await self.service.check()
        except Exception as exc:  # noqa: BLE001 - failed dependencies make this instance unready
            logger.warning(f"Readiness check failed ({type(exc).__name__})")
            return False
