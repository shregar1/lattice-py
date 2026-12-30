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

from exceptions.http import ConflictException
from repositories.abstraction import IRepository
from utilities.request.context import get_request_context


class LocalDocuments(IRepository):
    """Development store. Only server-generated keys and normalized UUIDs reach disk."""

    def __init__(self, root: Path):
        self.root = root

    async def ready(self) -> bool:
        await asyncio.to_thread(self.root.mkdir, parents=True, mode=0o700, exist_ok=True)
        return os.access(self.root, os.W_OK)

    def _object(self, key: str) -> Path:
        return self.root / f"{UUID(key)}.bin"

    async def upload_bytes(self, key: str, data: bytes, content_type: str) -> None:
        await asyncio.to_thread(self._write, self._object(key), data)

    async def delete_object(self, key: str) -> None:
        await asyncio.to_thread(self._object(key).unlink, missing_ok=True)

    @asynccontextmanager
    async def claim_upload(self, urn: UUID) -> AsyncIterator[None]:
        # Keep the inode stable across workers. OS releases the lock on crash.
        import fcntl

        self.root.mkdir(parents=True, mode=0o700, exist_ok=True)
        with (self.root / f".{urn}.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ConflictException("Document upload in progress, retry with the same key") from exc
            yield

    async def record(self, urn: UUID, **values: Any) -> None:
        payload = json.dumps(
            {"urn": urn, "tenant_urn": get_request_context("tenant_urn"), **values}, default=str
        ).encode()
        try:
            await asyncio.to_thread(self._write, self.root / f"{urn}.json", payload)
        except FileExistsError as exc:
            raise ConflictException("Document already exists") from exc

    async def find_by_urn(self, urn: str) -> SimpleNamespace | None:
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
        self.root.mkdir(parents=True, mode=0o700, exist_ok=True)
        with NamedTemporaryFile(dir=self.root) as temp:
            temp.write(data)
            temp.flush()
            # Publish a complete file only if the destination is still free.
            os.link(temp.name, path)
