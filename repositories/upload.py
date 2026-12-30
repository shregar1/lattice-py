"""Persist document metadata and coordinate concurrent upload claims.

Import UploadRepository from repositories.upload. Obtain the repository through its dependency provider.

Class:
    UploadRepository: Persist document metadata and coordinate concurrent upload claims.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.upload import UploadRepository
    >>> callable(UploadRepository.ready)
    True
"""

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import Depends
from sqlalchemy import ColumnElement, and_, insert, select, text
from sqlalchemy.exc import SQLAlchemyError

from constants.exception import ExceptionMessage
from constants.layer.model import Model
from dependencies.exception import ExceptionDependency
from dependencies.model import ModelDependency
from exceptions.app import BadGatewayException, ConflictException, ForbiddenException
from models.document import Document
from repositories.abstraction import ISQLRepository
from repositories.storage_binding import StorageMismatch, require_binding
from utilities.request.context import get_request_context
from utilities.storage.s3 import S3StorageUtility

_READINESS = text("""
    SELECT NOT pg_is_in_recovery() AND current_setting('transaction_read_only') = 'off'
        AND has_table_privilege('public.document', 'INSERT')
        AND has_sequence_privilege(pg_get_serial_sequence('public.document', 'id'), 'USAGE')
        AND has_table_privilege('public.upload_attempt', 'INSERT')
        AND has_table_privilege('public.upload_attempt', 'DELETE')
        AND has_table_privilege('public.upload_attempt', 'SELECT')
        AND (
            SELECT count(DISTINCT a.attname) = 2
            FROM pg_constraint AS c
            JOIN pg_attribute AS a ON a.attrelid = c.conrelid AND c.conkey = ARRAY[a.attnum]
            WHERE c.conrelid = 'public.document'::regclass
              AND c.contype = 'u' AND c.convalidated AND a.attname IN ('urn', 'storage_key')
        ) AS ready
""")


_MODEL = Depends(ModelDependency(Model.DOCUMENT))


class UploadRepository(ISQLRepository):
    """Persist document metadata and coordinate concurrent upload claims.

    Attributes:
        storage (S3StorageUtility | None): Backend responsible for reading and writing data.
        entity (str): Name used to identify the component within its layer.

    Methods:
        ready() (bool): Return ready for UploadRepository.
        attempt(urn, key, bucket) (AsyncIterator[None]): Reserve before PUT. Rollback restores the reservation for later reconciliation.
        claim_upload(urn) (AsyncIterator[None]): Claim upload.
        forget_attempt(key) (None): Process forget attempt for UploadRepository.
        committed_objects() (AsyncIterator[tuple[str, str | None]]): Return committed objects for UploadRepository.
        committed_keys() (AsyncIterator[str]): Return committed keys for UploadRepository.
        stale_keys(bucket) (AsyncIterator[str]): Return stale keys for UploadRepository.
        claim_cleanup(bucket, key) (AsyncIterator[bool]): Claim cleanup.
        record(urn, owner, storage_key, file_name, content_type, size_bytes, created_at, sha256=None, replay_key_hash=None) (Document): Store metadata for an uploaded document.

    Example:
        >>> from repositories.upload import UploadRepository
        >>> callable(UploadRepository.ready)
        True
    """

    def __init__(
        self, *, model: type[Document] = _MODEL, storage: S3StorageUtility | None = None, **kwargs: Any
    ) -> None:
        """Initialize UploadRepository with model, storage, kwargs.

        Args:
            model (type[Document]): Model type used to represent stored records.
            storage (S3StorageUtility | None): Backend responsible for reading and writing data.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(model=_MODEL.dependency.resolve() if model is _MODEL else model, **kwargs)
        self.storage = storage

    def _belongs_to(self, row: Mapping[str, Any], user_urn: str) -> ColumnElement[bool]:
        """Return belongs to for UploadRepository.

        Args:
            row (Mapping[str, Any]): Row.
            user_urn (str): Stable identifier of the authenticated user.

        Returns:
            ColumnElement[bool]: Belongs to result for UploadRepository.

        Raises:
            None.
        """
        return and_(
            row["owner"] == user_urn,
            row["tenant_urn"].is_not_distinct_from(get_request_context("tenant_urn")),
        )

    async def ready(self) -> bool:
        """Return ready for UploadRepository.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        try:
            async with self.postgres_database.transaction() as connection:
                if self.storage is not None:
                    await require_binding(
                        self.postgres_database, self.storage.bucket, self.storage.endpoint_url
                    )
                await connection.execute(select(self.model.__table__).limit(0))
                return bool((await connection.execute(_READINESS)).scalar_one())
        except (SQLAlchemyError, OSError, StorageMismatch, ValueError):
            return False

    @asynccontextmanager
    async def attempt(self, urn: UUID, key: str, bucket: str) -> AsyncIterator[None]:
        """Reserve before PUT. Rollback restores the reservation for later reconciliation.

        Args:
            urn (UUID): Stable resource or transaction identifier.
            key (str): Lookup key for the requested entry.
            bucket (str): Object storage bucket.

        Returns:
            AsyncIterator[None]: Values yielded during attempt.

        Raises:
            RuntimeError: An upload attempt must own its transaction. Upload reservation is unavailable.
            BadGatewayException: Document storage is unavailable.
        """
        db = self.postgres_database
        if db.current_connection is not None:
            raise RuntimeError("An upload attempt must own its transaction")
        # Traffic can arrive between probes. Refuse a misconfigured writer before any PUT.
        if self.storage is not None:
            try:
                await require_binding(db, bucket, self.storage.endpoint_url)
            except StorageMismatch as exc:
                raise ExceptionDependency.create(
                    BadGatewayException, "Document storage is unavailable"
                ) from exc
        await db.execute(
            text("""INSERT INTO public.upload_attempt (storage_key, urn, bucket)
                    VALUES (:key, :urn, :bucket)""").bindparams(key=key, urn=urn, bucket=bucket)
        )
        async with db.transaction() as connection:
            # This uncommitted delete locks the attempt through PUT and metadata commit.
            # Concurrent cleanup skips the lock. A process exit restores the pending row.
            result = await connection.execute(
                text("DELETE FROM public.upload_attempt WHERE storage_key = :key RETURNING urn"),
                {"key": key},
            )
            if result.scalar_one_or_none() != urn:
                raise RuntimeError("Upload reservation is unavailable")
            yield

    @asynccontextmanager
    async def claim_upload(self, urn: UUID) -> AsyncIterator[None]:
        """Claim upload.

        Args:
            urn (UUID): Stable resource or transaction identifier.

        Returns:
            AsyncIterator[None]: Values yielded during claim upload.

        Raises:
            RuntimeError: Upload claim requires an active attempt.
            ConflictException: Document upload in progress, retry with the same key.
        """
        connection = self.postgres_database.current_connection
        if connection is None:
            raise RuntimeError("Upload claim requires an active attempt")
        locked = await connection.scalar(
            text("SELECT pg_try_advisory_xact_lock(hashtextextended(:target, 0))"),
            {"target": f"document:{urn}"},
        )
        if not locked:
            raise ExceptionDependency.create(
                ConflictException, "Document upload in progress, retry with the same key"
            )
        yield

    async def forget_attempt(self, key: str) -> None:
        """Process forget attempt for UploadRepository.

        Args:
            key (str): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            None.
        """
        await self.postgres_database.execute(
            text("DELETE FROM public.upload_attempt WHERE storage_key = :key").bindparams(key=key)
        )

    async def committed_objects(self) -> AsyncIterator[tuple[str, str | None]]:
        """Return committed objects for UploadRepository.

        Args:
            None.

        Returns:
            AsyncIterator[tuple[str, str | None]]: Values yielded during committed objects.

        Raises:
            None.
        """
        cursor = ""
        keys = self.model.__table__.c.storage_key
        while batch := await self.postgres_database.fetch(
            select(keys, self.model.__table__.c.sha256).where(keys > cursor).order_by(keys).limit(200)
        ):
            for row in batch:
                cursor = row["storage_key"]
                yield cursor, row["sha256"]

    async def committed_keys(self) -> AsyncIterator[str]:
        """Return committed keys for UploadRepository.

        Args:
            None.

        Returns:
            AsyncIterator[str]: Values yielded during committed keys.

        Raises:
            None.
        """
        async for key, _ in self.committed_objects():
            yield key

    async def stale_keys(self, bucket: str) -> AsyncIterator[str]:
        """Return stale keys for UploadRepository.

        Args:
            bucket (str): Object storage bucket.

        Returns:
            AsyncIterator[str]: Values yielded during stale keys.

        Raises:
            None.
        """
        cursor = ""
        query = text("""
            SELECT storage_key FROM public.upload_attempt a
            WHERE bucket = :bucket AND storage_key > :cursor
              AND created_at < now() - interval '24 hours'
              AND NOT EXISTS (SELECT FROM public.document d WHERE d.storage_key = a.storage_key)
            ORDER BY storage_key LIMIT 200
        """)
        while batch := await self.postgres_database.fetch(query.bindparams(bucket=bucket, cursor=cursor)):
            for row in batch:
                cursor = row["storage_key"]
                yield cursor

    @asynccontextmanager
    async def claim_cleanup(self, bucket: str, key: str) -> AsyncIterator[bool]:
        # Repeat eligibility under a row lock. A live upload has already locked
        # its own row, even when it has been in flight longer than 24 hours.
        """Claim cleanup.

        Args:
            bucket (str): Object storage bucket.
            key (str): Lookup key for the requested entry.

        Returns:
            AsyncIterator[bool]: Values yielded during claim cleanup.

        Raises:
            None.
        """
        query = text("""
            SELECT a.storage_key FROM public.upload_attempt a
            WHERE bucket = :bucket AND a.storage_key = :key
              AND created_at < now() - interval '24 hours'
              AND NOT EXISTS (SELECT FROM public.document d WHERE d.storage_key = a.storage_key)
            FOR UPDATE OF a SKIP LOCKED
        """)
        async with self.postgres_database.transaction() as connection:
            row = await connection.execute(query, {"bucket": bucket, "key": key})
            claimed = row.scalar_one_or_none() is not None
            yield claimed
            if claimed:
                await connection.execute(
                    text("DELETE FROM public.upload_attempt WHERE storage_key = :key"), {"key": key}
                )

    async def record(
        self,
        urn: UUID,
        owner: str,
        storage_key: str,
        file_name: str,
        content_type: str,
        size_bytes: int,
        created_at: datetime,
        sha256: str | None = None,
        replay_key_hash: str | None = None,
    ) -> Document:
        # Both sides of this ownership check are known before opening a connection.
        """Store metadata for an uploaded document.

        Args:
            urn (UUID): Stable resource or transaction identifier.
            owner (str): Principal or squad responsible for this resource.
            storage_key (str): Storage key.
            file_name (str): File name.
            content_type (str): Media type of the payload.
            size_bytes (int): Size bytes.
            created_at (datetime): Time the record was created.
            sha256 (str | None): Sha256.
            replay_key_hash (str | None): Replay key hash.

        Returns:
            Document: Record result for UploadRepository.

        Raises:
            ForbiddenException: When user and owner != str(user) evaluates to true.
        """
        user = get_request_context("user_urn")
        if user and owner != str(user):
            raise ExceptionDependency.create(ForbiddenException, ExceptionMessage.FORBIDDEN)
        table = self.model.__table__
        query = insert(table).values(
            urn=urn,
            owner=owner,
            tenant_urn=get_request_context("tenant_urn"),
            storage_key=storage_key,
            file_name=file_name,
            content_type=content_type,
            size_bytes=size_bytes,
            sha256=sha256,
            replay_key_hash=replay_key_hash,
            created_at=created_at,
        )
        rows = await self.run_query(query.returning(*table.c))
        return rows[0]

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "UploadRepository"
