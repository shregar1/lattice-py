"""Persist each private read before the response can leave the application.

Import StaffAccessService from services.staff_access. Resolve the service through its dependency provider before invoking business operations.

Class:
    StaffAccessService: Persist each private read before the response can leave the application.

Method:
    None.

Var:
    None.

Example:
    >>> from services.staff_access import StaffAccessService
    >>> from inspect import signature
    >>> 'event' in signature(StaffAccessService.record).parameters
    True
"""

from typing import Any

from repositories.middleware_log import MiddlewareLogRepository
from services.abstraction import IService


class StaffAccessService(IService):
    """Persist each private read before the response can leave the application.

    Attributes:
        repository (MiddlewareLogRepository): Data access implementation for this operation.

    Methods:
        record(event) (None): Record staff access service.

    Example:
        >>> from services.staff_access import StaffAccessService
        >>> from inspect import signature
        >>> 'event' in signature(StaffAccessService.record).parameters
        True
    """

    def __init__(self, repository: MiddlewareLogRepository) -> None:
        """Initialize StaffAccessService with repository.

        Args:
            repository (MiddlewareLogRepository): Data access implementation for this operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.repository = repository

    async def record(self, event: dict[str, Any]) -> None:
        """Record staff access service.

        Args:
            event (dict[str, Any]): Event.

        Returns:
            None.

        Raises:
            None.
        """
        await self.repository.record_staff_access(event)
