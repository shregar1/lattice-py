"""Define upload services types.

Supply storage and metadata providers to the upload service. Run the service with a validated document request.

Class:
    Storage: Define storage behavior for Protocol.
    Records: Define records behavior for Protocol.
    UploadService: Validate document uploads and coordinate storage with metadata persistence.

Method:
    None.

Var:
    None.

Example:
    >>> from services.upload import Storage
    >>> from inspect import signature
    >>> 'key' in signature(Storage.upload_bytes).parameters
    True
"""

import asyncio
import hashlib
import json
from contextlib import AbstractAsyncContextManager, nullcontext
from datetime import UTC, datetime, timedelta
from typing import Any, Protocol
from uuid import UUID, uuid4

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from constants.layer.repository import Repository
from constants.layer.utility import Utility
from dependencies.dto import dto_type
from dependencies.exception import ExceptionDependency
from dependencies.repository import RepositoryDependency
from dependencies.utility import UtilityDependency
from dtos.request.document.upload import UploadDocumentRequestDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from exceptions.app import BadGatewayException, ConflictException, UnauthorizedException
from repositories.upload import UploadRepository
from services.abstraction import IRequestService
from utilities.document.claims import UploadClaims
from utilities.document.scanner import DocumentScanner
from utilities.document.uploads import read_document_bytes, safe_document_filename, verify_document_type
from utilities.metrics import increment
from utilities.request.context import get_request_context, set_request_context


class Storage(Protocol):
    """Define storage behavior for Protocol.

    Attributes:
        None.

    Methods:
        upload_bytes(key, data, content_type) (Any): Upload bytes.
        delete_object(key) (Any): Delete object.
        ready() (bool): Return ready for Storage.

    Example:
        >>> from services.upload import Storage
        >>> from inspect import signature
        >>> 'key' in signature(Storage.upload_bytes).parameters
        True
    """

    async def upload_bytes(self, key: str, data: bytes, content_type: str) -> Any:
        """Upload bytes.

        Args:
            key (str): Lookup key for the requested entry.
            data (bytes): Input data for this operation.
            content_type (str): Media type of the payload.

        Returns:
            Any: Upload bytes result for Storage.

        Raises:
            None.
        """
        ...

    async def delete_object(self, key: str) -> Any:
        """Delete object.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            Any: Delete object result for Storage.

        Raises:
            None.
        """
        ...

    async def ready(self) -> bool:
        """Return ready for Storage.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        ...


class Records(Protocol):
    """Define records behavior for Protocol.

    Attributes:
        None.

    Methods:
        find_by_urn(urn) (Any): Find by urn.
        claim_upload(urn) (AbstractAsyncContextManager[None]): Claim upload.
        record(urn, owner, storage_key, file_name, content_type, size_bytes, created_at, sha256, replay_key_hash=None) (Any): Record records.
        ready() (bool): Return ready for Records.

    Example:
        >>> from services.upload import Records
        >>> from inspect import signature
        >>> 'urn' in signature(Records.find_by_urn).parameters
        True
    """

    async def find_by_urn(self, urn: str) -> Any:
        """Find by urn.

        Args:
            urn (str): Stable resource or transaction identifier.

        Returns:
            Any: By urn returned to the caller.

        Raises:
            None.
        """
        ...

    def claim_upload(self, urn: UUID) -> AbstractAsyncContextManager[None]:
        """Claim upload.

        Args:
            urn (UUID): Stable resource or transaction identifier.

        Returns:
            AbstractAsyncContextManager[None]: Claim upload result for Records.

        Raises:
            None.
        """
        ...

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
    ) -> Any:
        """Record records.

        Args:
            urn (UUID): Stable resource or transaction identifier.
            owner (str): Principal or squad responsible for this resource.
            storage_key (str): Storage key.
            file_name (str): File name.
            content_type (str): Media type of the payload.
            size_bytes (int): Size bytes.
            created_at (datetime): Time the record was created.
            sha256 (str): Sha256.
            replay_key_hash (str | None): Replay key hash.

        Returns:
            Any: Record result for Records.

        Raises:
            None.
        """
        ...

    async def ready(self) -> bool:
        """Return ready for Records.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        ...


_CLAIMS = Depends(UtilityDependency(Utility.UPLOAD_CLAIMS))
_SCANNER = Depends(UtilityDependency(Utility.DOCUMENT_SCANNER))
_STORAGE = Depends(UtilityDependency(Utility.STORAGE_S3))
_RECORDS = Depends(RepositoryDependency(Repository.UPLOAD))


class UploadService(IRequestService):
    """Validate document uploads and coordinate storage with metadata persistence.

    Attributes:
        scanner (Any): Scanner.
        claims (Any): Claims.
        storage (Storage): Backend responsible for reading and writing data.
        records (Records): Records.

    Methods:
        run(request) (UploadDocumentResponseDTO): Check ownership and replay state before persisting the document.

    Example:
        >>> from services.upload import UploadService
        >>> from inspect import signature
        >>> 'request' in signature(UploadService.run).parameters
        True
    """

    def __init__(
        self,
        storage: Storage = _STORAGE,
        records: Records = _RECORDS,
        scanner: DocumentScanner | None = _SCANNER,
        claims: UploadClaims = _CLAIMS,
    ):
        """Initialize UploadService.

        Args:
            storage (Storage): Backend responsible for reading and writing data.
            records (Records): Records.
            scanner (DocumentScanner | None): Scanner.
            claims (UploadClaims): Claims.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.scanner = None if scanner is _SCANNER else scanner
        self.claims = UtilityDependency(Utility.UPLOAD_CLAIMS).resolve() if claims is _CLAIMS else claims
        self.storage = storage
        self.records = records

    async def run(self, request: UploadDocumentRequestDTO) -> UploadDocumentResponseDTO:
        """Check ownership and replay state before persisting the document.

        Args:
            request (UploadDocumentRequestDTO): Incoming request and its scoped state.

        Returns:
            UploadDocumentResponseDTO: Outcome of the upload service operation.

        Raises:
            UnauthorizedException: Invalid identity.
        """
        owner = get_request_context("user_urn")
        if not isinstance(owner, str) or not owner.strip() or len(owner) > 255:
            raise ExceptionDependency.create(UnauthorizedException, "Invalid identity")
        replay_key = None
        if self.idempotency_key:
            scope = ["POST", str(request.urn), get_request_context("tenant_urn"), owner, self.idempotency_key]
            replay_key = hashlib.sha256(json.dumps(scope).encode()).hexdigest()
        async with self.claims.hold(replay_key) if replay_key else nullcontext():
            return await self._upload(request, owner, replay_key)

    async def _upload(
        self, request: UploadDocumentRequestDTO, owner: str, replay_key: str | None
    ) -> UploadDocumentResponseDTO:
        """Upload upload service.

        Args:
            request (UploadDocumentRequestDTO): Incoming request and its scoped state.
            owner (str): Principal or squad responsible for this resource.
            replay_key (str | None): Replay key.

        Returns:
            UploadDocumentResponseDTO: Upload result for UploadService.

        Raises:
            asyncio.CancelledError: When cancelled evaluates to true.
        """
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
        document = dto_type(UploadDocumentResponseDTO)(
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
        """Return previous for UploadService.

        Args:
            urn (str): Stable resource or transaction identifier.
            replay_key (str): Replay key.
            digest (str): Digest.
            name (str): Name that identifies the requested item.

        Returns:
            UploadDocumentResponseDTO | None: Previous result for UploadService.

        Raises:
            ConflictException: Document already exists. This key was already used with a different payload.
        """
        row = await self.records.find_by_urn(urn)
        if row is None:
            return None
        created = row.created_at
        if isinstance(created, str):
            created = datetime.fromisoformat(created)
        if getattr(row, "replay_key_hash", None) != replay_key or created <= datetime.now(UTC) - timedelta(
            hours=24
        ):
            raise ExceptionDependency.create(ConflictException, "Document already exists")
        if row.sha256 != digest or row.file_name != name:
            raise ExceptionDependency.create(
                ConflictException, "This key was already used with a different payload"
            )
        self.logger.info("Replaying document upload")
        return dto_type(UploadDocumentResponseDTO)(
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
        """Persist upload service.

        Args:
            document (UploadDocumentResponseDTO): Document.
            data (bytes): Input data for this operation.
            owner (str): Principal or squad responsible for this resource.
            digest (str): Digest.
            replay_key (str | None): Replay key.

        Returns:
            UploadDocumentResponseDTO | None: Persist result for UploadService.

        Raises:
            BadGatewayException: Document storage is unavailable.
            RuntimeError: Storage refused deletion.
            ConflictException: Document already exists.
        """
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
                    raise ExceptionDependency.create(
                        BadGatewayException, "Document storage is unavailable"
                    ) from None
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
                raise ExceptionDependency.create(ConflictException, "Document already exists") from None
            raise
