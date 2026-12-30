from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, and_, insert, select, text
from sqlalchemy.exc import SQLAlchemyError

from constants.exception import ExceptionMessage
from exceptions.http import BadGatewayException, ConflictException, ForbiddenException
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


class UploadRepository(ISQLRepository):
    def __init__(self, *, storage: S3StorageUtility | None = None, **kwargs: Any) -> None:
        super().__init__(model=Document, **kwargs)
        self.storage = storage

    def _belongs_to(self, row: Mapping[str, Any], user_urn: str) -> ColumnElement[bool]:
        return and_(
            row["owner"] == user_urn,
            row["tenant_urn"].is_not_distinct_from(get_request_context("tenant_urn")),
        )

    async def ready(self) -> bool:
        try:
            async with self.postgres_database.transaction() as connection:
                if self.storage is not None:
                    await require_binding(
                        self.postgres_database, self.storage.bucket, self.storage.endpoint_url
                    )
                await connection.execute(select(Document.__table__).limit(0))
                return bool((await connection.execute(_READINESS)).scalar_one())
        except (SQLAlchemyError, OSError, StorageMismatch, ValueError):
            return False

    @asynccontextmanager
    async def attempt(self, urn: UUID, key: str, bucket: str) -> AsyncIterator[None]:
        """Reserve before PUT. Rollback restores the reservation for later reconciliation."""
        db = self.postgres_database
        if db.current_connection is not None:
            raise RuntimeError("An upload attempt must own its transaction")
        # Traffic can arrive between probes. Refuse a misconfigured writer before any PUT.
        if self.storage is not None:
            try:
                await require_binding(db, bucket, self.storage.endpoint_url)
            except StorageMismatch as exc:
                raise BadGatewayException("Document storage is unavailable") from exc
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
        connection = self.postgres_database.current_connection
        if connection is None:
            raise RuntimeError("Upload claim requires an active attempt")
        locked = await connection.scalar(
            text("SELECT pg_try_advisory_xact_lock(hashtextextended(:target, 0))"),
            {"target": f"document:{urn}"},
        )
        if not locked:
            raise ConflictException("Document upload in progress, retry with the same key")
        yield

    async def forget_attempt(self, key: str) -> None:
        await self.postgres_database.execute(
            text("DELETE FROM public.upload_attempt WHERE storage_key = :key").bindparams(key=key)
        )

    async def committed_objects(self) -> AsyncIterator[tuple[str, str | None]]:
        cursor = ""
        keys = Document.__table__.c.storage_key
        while batch := await self.postgres_database.fetch(
            select(keys, Document.__table__.c.sha256).where(keys > cursor).order_by(keys).limit(200)
        ):
            for row in batch:
                cursor = row["storage_key"]
                yield cursor, row["sha256"]

    async def committed_keys(self) -> AsyncIterator[str]:
        async for key, _ in self.committed_objects():
            yield key

    async def stale_keys(self, bucket: str) -> AsyncIterator[str]:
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
        user = get_request_context("user_urn")
        if user and owner != str(user):
            raise ForbiddenException(ExceptionMessage.FORBIDDEN)
        table = Document.__table__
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
        return "UploadRepository"
