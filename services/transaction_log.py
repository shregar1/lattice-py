"""Define transaction log writer behavior for IService.

Import TransactionLogWriter from services.transaction_log. Resolve the service through its dependency provider before invoking business operations.

Class:
    TransactionLogWriter: Define transaction log writer behavior for IService.

Method:
    None.

Var:
    None.

Example:
    >>> from services.transaction_log import TransactionLogWriter
    >>> hasattr(TransactionLogWriter, "MAX_QUEUED")
    True
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from repositories.middleware_log import MiddlewareLogRepository
from services.abstraction import IService
from startup import logger
from utilities.metrics import increment


class TransactionLogWriter(IService):
    """Define transaction log writer behavior for IService.

    Attributes:
        MAX_QUEUED (int): Named value for max queued.
        MAX_BATCH (int): Named value for max batch.
        STOP_SECONDS (int): Named value for stop seconds.
        repository (MiddlewareLogRepository): Data access implementation for this operation.
        queue (asyncio.Queue[dict[str, Any] | None] | None): Queue.

    Methods:
        running() (AsyncIterator[None]): Return running for TransactionLogWriter.
        record(event) (None): Record transaction log writer.

    Example:
        >>> from services.transaction_log import TransactionLogWriter
        >>> hasattr(TransactionLogWriter, "MAX_QUEUED")
        True
    """

    MAX_QUEUED = 2000
    MAX_BATCH = 100
    STOP_SECONDS = 5

    def __init__(self, repository: MiddlewareLogRepository) -> None:
        """Initialize TransactionLogWriter with repository.

        Args:
            repository (MiddlewareLogRepository): Data access implementation for this operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.repository = repository
        self.queue: asyncio.Queue[dict[str, Any] | None] | None = None

    @asynccontextmanager
    async def running(self) -> AsyncIterator[None]:
        """Return running for TransactionLogWriter.

        Args:
            None.

        Returns:
            AsyncIterator[None]: Values yielded during running.

        Raises:
            None.
        """
        queue = asyncio.Queue(self.MAX_QUEUED)
        self.queue = queue
        task = asyncio.create_task(self._run(queue))
        try:
            yield
        finally:
            self.queue = None
            try:
                async with asyncio.timeout(self.STOP_SECONDS):
                    await queue.put(None)
                    await task
            except TimeoutError:
                # The batch in flight when the deadline passed is not counted.
                increment("transaction_log_drops", queue.qsize())
                logger.error("Timed out flushing transaction logs")
            finally:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    def record(self, event: dict[str, Any]) -> None:
        """Record transaction log writer.

        Args:
            event (dict[str, Any]): Event.

        Returns:
            None.

        Raises:
            None.
        """
        if self.queue is None:
            increment("transaction_log_drops")
            logger.warning("Transaction log worker is offline, dropped one entry")
            return
        try:
            self.queue.put_nowait(event)
        except asyncio.QueueFull:
            increment("transaction_log_drops")
            logger.warning("Transaction log queue full, dropped one entry")

    async def _run(self, queue: asyncio.Queue[dict[str, Any] | None]) -> None:
        """Run transaction log writer.

        Args:
            queue (asyncio.Queue[dict[str, Any] | None]): Queue.

        Returns:
            None.

        Raises:
            None.
        """
        while True:
            first = await queue.get()
            if first is None:
                return
            batch = [first]
            stopping = False
            while len(batch) < self.MAX_BATCH and not queue.empty():
                event = queue.get_nowait()
                if event is None:
                    stopping = True
                    break
                batch.append(event)
            try:
                await self.repository.record_transactions(batch)
            except Exception as exc:  # noqa: BLE001 - a failed batch must not stop later writes
                increment("transaction_log_drops", len(batch))
                logger.error("Failed to store {} transaction logs ({})", len(batch), type(exc).__name__)
            if stopping:
                return
