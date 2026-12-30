"""Reject overlapping keyed uploads before parsing and scanning file bytes.

Import UploadClaims from utilities.document.claims.

Class:
    UploadClaims: Define upload claims behavior for IDocumentUtility.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.document.claims import UploadClaims
    >>> from inspect import signature
    >>> 'key' in signature(UploadClaims.hold).parameters
    True
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from threading import Lock

from redis.asyncio import Redis
from redis.exceptions import RedisError

from dependencies.exception import ExceptionDependency
from exceptions.app import ConflictException, ServiceUnavailableException
from utilities.document.abstraction import IDocumentUtility
from utilities.metrics import increment


class UploadClaims(IDocumentUtility):
    """Define upload claims behavior for IDocumentUtility.

    Attributes:
        client (Redis | None): Client used to communicate with the underlying service.
        prefix (str): Prefix.
        guard (Lock): Guard.
        active (set[str]): Active.

    Methods:
        hold(key) (AsyncIterator[None]): Return hold for UploadClaims.

    Example:
        >>> from utilities.document.claims import UploadClaims
        >>> from inspect import signature
        >>> 'key' in signature(UploadClaims.hold).parameters
        True
    """

    def __init__(self, client: Redis | None = None, prefix: str = "lattice:"):
        """Initialize UploadClaims with client, prefix.

        Args:
            client (Redis | None): Client used to communicate with the underlying service.
            prefix (str): Prefix.

        Returns:
            None.

        Raises:
            None.
        """
        self.client = client
        self.prefix = prefix
        self.guard = Lock()
        self.active: set[str] = set()

    @asynccontextmanager
    async def hold(self, key: str) -> AsyncIterator[None]:
        """Return hold for UploadClaims.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            AsyncIterator[None]: Values yielded during hold.

        Raises:
            ConflictException: When key in self.active evaluates to true. When not acquired evaluates to true.
            ServiceUnavailableException: Upload coordination unavailable.
        """
        busy = "Document upload in progress, retry with the same key"
        if self.client is None:
            with self.guard:
                if key in self.active:
                    raise ExceptionDependency.create(ConflictException, busy)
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
            raise ExceptionDependency.create(
                ServiceUnavailableException, "Upload coordination unavailable"
            ) from exc
        if not acquired:
            raise ExceptionDependency.create(ConflictException, busy)
        try:
            yield
        finally:
            try:
                await lease.release()
            except RedisError:
                # A committed response must not become a failure on cleanup.
                increment("upload_claim_release_failures")
