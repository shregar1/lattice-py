"""Development store. Only server-generated keys and normalized UUIDs reach disk.

Import LocalDocuments from repositories.local_upload. Obtain the repository through its dependency provider.

Class:
    LocalDocuments: Development store. Only server-generated keys and normalized UUIDs reach disk.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.local_upload import LocalDocuments
    >>> callable(LocalDocuments.ready)
    True
"""

import asyncio
import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from types import SimpleNamespace
from typing import Any
from uuid import UUID

from dependencies.exception import ExceptionDependency
from exceptions.app import ConflictException
from repositories.abstraction import IRepository
from utilities.request.context import get_request_context


class LocalDocuments(IRepository):
    """Development store. Only server-generated keys and normalized UUIDs reach disk.

    Attributes:
        root (Path): Base directory for related files.

    Methods:
        ready() (bool): Return ready for LocalDocuments.
        upload_bytes(key, data, content_type) (None): Upload bytes.
        delete_object(key) (None): Delete object.
        claim_upload(urn) (AsyncIterator[None]): Claim upload.
        record(urn, **values) (None): Record local documents.
        find_by_urn(urn) (SimpleNamespace | None): Find by urn.

    Example:
        >>> from repositories.local_upload import LocalDocuments
        >>> callable(LocalDocuments.ready)
        True
    """

    def __init__(self, root: Path):
        """Initialize LocalDocuments with root.

        Args:
            root (Path): Base directory for related files.

        Returns:
            None.

        Raises:
            None.
        """
        self.root = root

    async def ready(self) -> bool:
        """Return ready for LocalDocuments.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        await asyncio.to_thread(self.root.mkdir, parents=True, mode=0o700, exist_ok=True)
        return os.access(self.root, os.W_OK)

    def _object(self, key: str) -> Path:
        """Return object for LocalDocuments.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            Path: Object result for LocalDocuments.

        Raises:
            None.
        """
        return self.root / f"{UUID(key)}.bin"

    async def upload_bytes(self, key: str, data: bytes, content_type: str) -> None:
        """Upload bytes.

        Args:
            key (str): Lookup key for the requested entry.
            data (bytes): Input data for this operation.
            content_type (str): Media type of the payload.

        Returns:
            None.

        Raises:
            None.
        """
        await asyncio.to_thread(self._write, self._object(key), data)

    async def delete_object(self, key: str) -> None:
        """Delete object.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            None.
        """
        await asyncio.to_thread(self._object(key).unlink, missing_ok=True)

    @asynccontextmanager
    async def claim_upload(self, urn: UUID) -> AsyncIterator[None]:
        # Keep the inode stable across workers. OS releases the lock on crash.
        """Claim upload.

        Args:
            urn (UUID): Stable resource or transaction identifier.

        Returns:
            AsyncIterator[None]: Values yielded during claim upload.

        Raises:
            ConflictException: Document upload in progress, retry with the same key.
        """
        import fcntl

        self.root.mkdir(parents=True, mode=0o700, exist_ok=True)
        with (self.root / f".{urn}.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ExceptionDependency.create(
                    ConflictException, "Document upload in progress, retry with the same key"
                ) from exc
            yield

    async def record(self, urn: UUID, **values: Any) -> None:
        """Record local documents.

        Args:
            urn (UUID): Stable resource or transaction identifier.
            values (Any): Values.

        Returns:
            None.

        Raises:
            ConflictException: Document already exists.
        """
        payload = json.dumps(
            {"urn": urn, "tenant_urn": get_request_context("tenant_urn"), **values}, default=str
        ).encode()
        try:
            await asyncio.to_thread(self._write, self.root / f"{urn}.json", payload)
        except FileExistsError as exc:
            raise ExceptionDependency.create(ConflictException, "Document already exists") from exc

    async def find_by_urn(self, urn: str) -> SimpleNamespace | None:
        """Find by urn.

        Args:
            urn (str): Stable resource or transaction identifier.

        Returns:
            SimpleNamespace | None: By urn returned to the caller.

        Raises:
            None.
        """
        try:
            text = await asyncio.to_thread((self.root / f"{UUID(urn)}.json").read_text, encoding="utf-8")
        except FileNotFoundError:
            return None
        row = json.loads(text)
        if row.get("owner") != get_request_context("user_urn") or row.get(
            "tenant_urn"
        ) != get_request_context("tenant_urn"):
            return None
        row.setdefault("tenant_urn", None)
        return SimpleNamespace(**row)

    def _write(self, path: Path, data: bytes) -> None:
        """Write local documents.

        Args:
            path (Path): Location of the target resource.
            data (bytes): Input data for this operation.

        Returns:
            None.

        Raises:
            None.
        """
        self.root.mkdir(parents=True, mode=0o700, exist_ok=True)
        with NamedTemporaryFile(dir=self.root) as temp:
            temp.write(data)
            temp.flush()
            # Publish a complete file only if the destination is still free.
            os.link(temp.name, path)
