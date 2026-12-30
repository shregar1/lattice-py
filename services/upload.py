import asyncio
import hashlib
import json
from contextlib import AbstractAsyncContextManager, nullcontext
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol
from uuid import UUID, uuid4

from fastapi import Depends, Request
from sqlalchemy.exc import IntegrityError

from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from exceptions.http import BadGatewayException, ConflictException, UnauthorizedException
from repositories.upload import UploadRepository
from services.abstraction import IRequestService
from utilities.document.claims import UploadClaims
from utilities.document.scanner import DocumentScanner
from utilities.document.uploads import read_document_bytes, safe_document_filename, verify_document_type
from utilities.metrics import increment
from utilities.request.context import get_request_context, set_request_context


class Storage(Protocol):
    async def upload_bytes(self, key: str, data: bytes, content_type: str) -> Any: ...
    async def delete_object(self, key: str) -> Any: ...
    async def ready(self) -> bool: ...


class Records(Protocol):
    async def find_by_urn(self, urn: str) -> Any: ...
    def claim_upload(self, urn: UUID) -> AbstractAsyncContextManager[None]: ...
    async def record(
        self,
        urn: UUID,
        owner: str,
        storage_key: str,
        file_name: str,
        content_type: str,
        size_bytes: int,
        created_at: datetime,
        sha256: str,
        replay_key_hash: str | None = None,
    ) -> Any: ...
    async def ready(self) -> bool: ...


async def get_storage(request: Request) -> Storage:
    return request.app.state.storage


async def get_records(request: Request) -> Records:
    return request.app.state.records


async def get_scanner(request: Request) -> DocumentScanner | None:
    return request.app.state.scanner


async def get_claims(request: Request) -> UploadClaims:
    return request.app.state.upload_claims


_CLAIMS = Depends(get_claims)
_SCANNER = Depends(get_scanner)
_STORAGE = Depends(get_storage)
_RECORDS = Depends(get_records)


class UploadService(IRequestService):
    def __init__(
        self,
        storage: Storage = _STORAGE,
        records: Records = _RECORDS,
        scanner: DocumentScanner | None = _SCANNER,
        claims: UploadClaims = _CLAIMS,
    ):
        super().__init__()
        self.scanner = None if scanner is _SCANNER else scanner
        self.claims = UploadClaims() if claims is _CLAIMS else claims
        self.storage = storage
        self.records = records

    async def run(self, request: UploadDocumentRequestDTO) -> UploadDocumentResponseDTO:
        owner = get_request_context("user_urn")
        if not isinstance(owner, str) or not owner.strip() or len(owner) > 255:
            raise UnauthorizedException("Invalid identity")
        replay_key = None
        if self.idempotency_key:
            scope = ["POST", str(request.urn), get_request_context("tenant_urn"), owner, self.idempotency_key]
            replay_key = hashlib.sha256(json.dumps(scope).encode()).hexdigest()
        async with self.claims.hold(replay_key) if replay_key else nullcontext():
            return await self._upload(request, owner, replay_key)

    async def _upload(
        self, request: UploadDocumentRequestDTO, owner: str, replay_key: str | None
    ) -> UploadDocumentResponseDTO:
        name = safe_document_filename(request.file.filename)
        data = await read_document_bytes(request.file)
        content_type = await asyncio.to_thread(verify_document_type, data, name)
        digest = await asyncio.to_thread(lambda: hashlib.sha256(data).hexdigest())
        if replay_key:
            previous = await self._previous(str(request.urn), replay_key, digest, name)
            if previous:
                set_request_context(upload_replayed=True)
                return previous
        if self.scanner is not None:
            await self.scanner.scan(data)
        document = UploadDocumentResponseDTO(
            urn=str(request.urn),
            file_name=name,
            content_type=content_type,
            size_bytes=len(data),
            created_at=datetime.now(UTC),
        )
        # Do not let a request cancellation interrupt the gap between object and metadata writes.
        save = asyncio.create_task(self._persist(document, data, owner, digest, replay_key))
        cancelled = False
        while not save.done():
            try:
                await asyncio.shield(save)
            except asyncio.CancelledError:
                # Repeated cancellations must not propagate to a pending commit.
                cancelled = True
        previous = save.result()
        if cancelled:
            raise asyncio.CancelledError
        if replay_key:
            set_request_context(upload_replayed=previous is not None)
        return previous or document

    async def _previous(
        self, urn: str, replay_key: str, digest: str, name: str
    ) -> UploadDocumentResponseDTO | None:
        # Both repositories filter by authenticated owner and tenant.
        row = await self.records.find_by_urn(urn)
        if row is None:
            return None
        created = row.created_at
        if isinstance(created, str):
            created = datetime.fromisoformat(created)
        if getattr(row, "replay_key_hash", None) != replay_key or created <= datetime.now(UTC) - timedelta(
            hours=24
        ):
            raise ConflictException("Document already exists")
        if row.sha256 != digest or row.file_name != name:
            raise ConflictException("This key was already used with a different payload")
        self.logger.info("Replaying document upload")
        return UploadDocumentResponseDTO(
            urn=urn,
            file_name=name,
            content_type=row.content_type,
            size_bytes=row.size_bytes,
            created_at=created,
        )

    async def _persist(
        self,
        document: UploadDocumentResponseDTO,
        data: bytes,
        owner: str,
        digest: str,
        replay_key: str | None,
    ) -> UploadDocumentResponseDTO | None:
        # Unique to this attempt so a duplicate UUID cannot replace another upload.
        key = str(uuid4())
        urn = UUID(document.urn)
        tracked = self.records if isinstance(self.records, UploadRepository) else None
        bucket = getattr(self.storage, "bucket", "") or ""
        attempt = tracked.attempt(urn, key, bucket) if tracked else nullcontext()
        uploaded = False
        try:
            claim = self.records.claim_upload(urn) if replay_key else nullcontext()
            async with attempt, claim:
                # A competing upload can commit between the fast lookup and the claim.
                if replay_key:
                    previous = await self._previous(document.urn, replay_key, digest, document.file_name)
                    if previous:
                        return previous
                try:
                    await self.storage.upload_bytes(key=key, data=data, content_type=document.content_type)
                except Exception as exc:  # noqa: BLE001 - normalize errors at the storage boundary
                    self.logger.error(f"Upload {key} failed ({type(exc).__name__})")
                    raise BadGatewayException("Document storage is unavailable") from None
                uploaded = True
                await self.records.record(
                    urn=urn,
                    owner=owner,
                    storage_key=key,
                    file_name=document.file_name,
                    content_type=document.content_type,
                    size_bytes=len(data),
                    sha256=digest,
                    created_at=document.created_at,
                    **({"replay_key_hash": replay_key} if replay_key else {}),
                )
            return None
        except (Exception, asyncio.CancelledError) as exc:
            if not uploaded:
                # A rejected claim rolled back the attempt deletion before PUT.
                if tracked and isinstance(exc, ConflictException):
                    await tracked.forget_attempt(key)
                raise
            rejected = isinstance(exc, IntegrityError) and not exc.connection_invalidated
            if not (rejected or isinstance(exc, ConflictException)):
                # A timeout, cancellation or connection failure may follow a successful COMMIT.
                increment("upload_uncertain_commits")
                self.logger.error(f"Check metadata for upload {key} before cleanup")
                raise
            try:
                if await self.storage.delete_object(key) is False:
                    raise RuntimeError("Storage refused deletion")
                if tracked:
                    await tracked.forget_attempt(key)
            except Exception as cleanup:  # noqa: BLE001 - preserve original database error
                increment("upload_cleanup_failures")
                self.logger.error(f"Orphaned upload {key} ({type(cleanup).__name__})")
            if isinstance(exc, IntegrityError) and getattr(exc.orig, "sqlstate", None) == "23505":
                raise ConflictException("Document already exists") from None
            raise
