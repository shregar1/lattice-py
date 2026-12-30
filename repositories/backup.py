"""Manage persistence for backup records.

Import BackupRepository, HISTORY, MISSING from repositories.backup. Obtain the repository through its dependency provider.

Class:
    BackupRepository: Manage persistence for backup records.

Method:
    None.

Var:
    HISTORY (str): Named value for history.
    MISSING (Any): Named value for missing.
    OBJECTS (Any): Named value for objects.

Example:
    >>> from repositories.backup import BackupRepository
    >>> from inspect import signature
    >>> 'bucket' in signature(BackupRepository.snapshot).parameters
    True
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy import text

from migrations import checksums
from repositories.abstraction import IRepository
from repositories.storage_binding import require_binding
from utilities.database.postgres import PostgresDatabaseUtility

HISTORY = "SELECT version, checksum FROM public.lattice_migrations ORDER BY version"
MISSING = text("""
    SELECT name FROM unnest(CAST(:names AS text[])) AS name
    WHERE to_regclass('public.' || quote_ident(name)) IS NULL
""")
OBJECTS = text("""
    SELECT storage_key AS key, size_bytes AS size, content_type, sha256 AS committed_sha256
    FROM public.document ORDER BY storage_key COLLATE "C"
""")


class BackupRepository(IRepository):
    """Manage persistence for backup records.

    Attributes:
        database (PostgresDatabaseUtility): Database used by this operation.

    Methods:
        snapshot(bucket, endpoint_url) (AsyncIterator[tuple]): Return snapshot for BackupRepository.
        require_empty() (None): Require empty.
        restored(tables) (AsyncIterator[None]): Return restored for BackupRepository.
        objects() (AsyncIterator[Any]): Return objects for BackupRepository.

    Example:
        >>> from repositories.backup import BackupRepository
        >>> from inspect import signature
        >>> 'bucket' in signature(BackupRepository.snapshot).parameters
        True
    """

    def __init__(self, database: PostgresDatabaseUtility) -> None:
        """Initialize BackupRepository with database.

        Args:
            database (PostgresDatabaseUtility): Database used by this operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__()
        self.database = database

    @asynccontextmanager
    async def snapshot(self, bucket: str, endpoint_url: str | None) -> AsyncIterator[tuple]:
        """Return snapshot for BackupRepository.

        Args:
            bucket (str): Object storage bucket.
            endpoint_url (str | None): Endpoint url.

        Returns:
            AsyncIterator[tuple]: Values yielded during snapshot.

        Raises:
            ValueError: Database migrations differ from this release. Use the backup tool that migrated it.
        """
        async with self.database.transaction() as connection:
            await connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            await require_binding(self.database, bucket, endpoint_url)
            # TABLES describes this release's schema. A database migrated by a newer
            # release has tables this dump would leave out while still recording them.
            history = [tuple(row) for row in await connection.exec_driver_sql(HISTORY)]
            if history != list(checksums().items()):
                raise ValueError(
                    "Database migrations differ from this release. Use the backup tool that migrated it"
                )
            snapshot, created = (
                await connection.exec_driver_sql("SELECT pg_export_snapshot(), transaction_timestamp()")
            ).one()
            yield snapshot, created, history

    async def require_empty(self) -> None:
        """Require empty.

        Args:
            None.

        Returns:
            None.

        Raises:
            ValueError: Recovery database must be empty.
        """
        occupied = await self.database.fetch_one(
            text("""
            SELECT 1 FROM pg_namespace n
            WHERE left(n.nspname, 3) <> 'pg_' AND n.nspname <> 'information_schema'
              AND (n.nspname <> 'public'
                   OR EXISTS (SELECT FROM pg_class WHERE relnamespace = n.oid)
                   OR EXISTS (SELECT FROM pg_proc WHERE pronamespace = n.oid)
                   OR EXISTS (SELECT FROM pg_type WHERE typnamespace = n.oid))
            LIMIT 1
        """)
        )
        if occupied:
            raise ValueError("Recovery database must be empty")

    @asynccontextmanager
    async def restored(self, tables: tuple[str, ...]) -> AsyncIterator[None]:
        # The archive carries its own migration history, so migrate() cannot
        # recreate a table that history records but the dump left out.
        """Return restored for BackupRepository.

        Args:
            tables (tuple[str, ...]): Tables.

        Returns:
            AsyncIterator[None]: Values yielded during restored.

        Raises:
            ValueError: Backup omits tables recorded in its migration history. Unexpected source reservations or storage binding in recovery database.
        """
        if await self.database.fetch(MISSING.bindparams(names=list(tables))):
            raise ValueError("Backup omits tables recorded in its migration history")
        async with self.database.transaction() as connection:
            if (
                await connection.exec_driver_sql("""
                SELECT EXISTS (SELECT FROM public.upload_attempt)
                    OR EXISTS (SELECT FROM public.lattice_storage)
            """)
            ).scalar_one():
                raise ValueError("Unexpected source reservations or storage binding in recovery database")
            yield

    @asynccontextmanager
    async def objects(self) -> AsyncIterator[Any]:
        """Return objects for BackupRepository.

        Args:
            None.

        Returns:
            AsyncIterator[Any]: Values yielded during objects.

        Raises:
            RuntimeError: Document streaming requires an active backup transaction.
        """
        connection = self.database.current_connection
        if connection is None:
            raise RuntimeError("Document streaming requires an active backup transaction")
        async with connection.stream(OBJECTS) as rows:
            yield rows
