"""Determine whether the dependencies required to serve requests are available.

Import ReadinessService from services.readiness. Resolve the service through its dependency provider before invoking business operations.

Class:
    ReadinessService: Determine whether the dependencies required to serve requests are available.

Method:
    None.

Var:
    None.

Example:
    >>> from services.readiness import ReadinessService
    >>> callable(ReadinessService.check)
    True
"""

from starlette.datastructures import State

from services.abstraction import IService


class ReadinessService(IService):
    """Determine whether the dependencies required to serve requests are available.

    Attributes:
        state (State): Resources attached to the application instance.

    Methods:
        check() (bool): Check the blocklist, storage, log sink, scanner and record store when configured.

    Example:
        >>> from services.readiness import ReadinessService
        >>> callable(ReadinessService.check)
        True
    """

    def __init__(self, state: State) -> None:
        """Initialize ReadinessService with state.

        Args:
            state (State): Resources attached to the application instance.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.state = state

    async def check(self) -> bool:
        """Check the blocklist, storage, log sink, scanner and record store when configured.

        Args:
            None.

        Returns:
            bool: Available returned to the caller.

        Raises:
            None.
        """
        state = self.state
        available = state.blacklist.ready and await state.storage.ready()
        if available:
            available = await state.logs.ready()
        if available and state.scanner is not None:
            available = await state.scanner.ready()
        if available and state.records is not state.storage:
            available = await state.records.ready()
        return available
