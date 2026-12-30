import asyncio

from orchestrator.abstraction import IOrchestrator
from services.readiness import ReadinessService
from startup import logger


class ReadinessOrchestrator(IOrchestrator):
    def __init__(self, service: ReadinessService) -> None:
        super().__init__()
        self.service = service

    async def execute(self) -> bool:
        try:
            async with asyncio.timeout(3):
                return await self.service.check()
        except Exception as exc:  # noqa: BLE001 - failed dependencies make this instance unready
            logger.warning(f"Readiness check failed ({type(exc).__name__})")
            return False
