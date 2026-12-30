from typing import Any

from repositories.middleware_log import MiddlewareLogRepository
from services.abstraction import IService


class StaffAccessService(IService):
    """Persist each private read before the response can leave the application."""

    def __init__(self, repository: MiddlewareLogRepository) -> None:
        super().__init__()
        self.repository = repository

    async def record(self, event: dict[str, Any]) -> None:
        await self.repository.record_staff_access(event)
