"""Reject overlapping keyed uploads before parsing and scanning file bytes."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from threading import Lock

from redis.asyncio import Redis
from redis.exceptions import RedisError

from exceptions.http import ConflictException, ServiceUnavailableException
from utilities.document.abstraction import IDocumentUtility
from utilities.metrics import increment


class UploadClaims(IDocumentUtility):
    def __init__(self, client: Redis | None = None, prefix: str = "lattice:"):
        self.client = client
        self.prefix = prefix
        self.guard = Lock()
        self.active: set[str] = set()

    @asynccontextmanager
    async def hold(self, key: str) -> AsyncIterator[None]:
        busy = "Document upload in progress, retry with the same key"
        if self.client is None:
            with self.guard:
                if key in self.active:
                    raise ConflictException(busy)
                self.active.add(key)
            try:
                yield
            finally:
                with self.guard:
                    self.active.remove(key)
            return

        # Bound crash recovery. The durable document claim still guards the
        # write if a stalled request outlives the lease.
        lease = self.client.lock(f"{self.prefix}upload:{key}", timeout=180, blocking=False)
        try:
            acquired = await lease.acquire()
        except RedisError as exc:
            raise ServiceUnavailableException("Upload coordination unavailable") from exc
        if not acquired:
            raise ConflictException(busy)
        try:
            yield
        finally:
            try:
                await lease.release()
            except RedisError:
                # A committed response must not become a failure on cleanup.
                increment("upload_claim_release_failures")
