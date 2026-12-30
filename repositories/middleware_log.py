import asyncio
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, Table, URL, create_engine, text
from sqlalchemy.pool import NullPool

from models.middleware_log import metadata, staff_access_log, transaction_log
from repositories.abstraction import IRepository
from utilities.database.postgres import PostgresDatabaseUtility


class MiddlewareLogRepository(IRepository):
    def __init__(self, database: PostgresDatabaseUtility | None, directory: Path) -> None:
        self.database = database
        self.directory = directory
        self.local: Engine | None = None
        if database is None:
            self.local = create_engine(
                URL.create("sqlite", database=str(directory / "middleware.sqlite3")),
                poolclass=NullPool,
                execution_options={"schema_translate_map": {"public": None}},
                hide_parameters=True,
            )

    async def initialize(self) -> None:
        if self.local is not None:
            self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            (self.directory / "middleware.sqlite3").touch(mode=0o600, exist_ok=True)
            await asyncio.to_thread(metadata.create_all, self.local)

    async def ready(self) -> bool:
        if self.database is None:
            return await asyncio.to_thread(self._local_ready)
        row = await self.database.fetch_one(
            text("""
            SELECT has_table_privilege('public.transaction_log', 'INSERT')
               AND has_table_privilege('public.staff_access_log', 'INSERT') AS ready
        """)
        )
        return bool(row and row["ready"])

    def _local_ready(self) -> bool:
        assert self.local is not None
        with self.local.connect() as connection:
            for table in (transaction_log, staff_access_log):
                connection.execute(table.select().limit(0))
        return True

    async def record_staff_access(self, event: dict[str, Any]) -> None:
        await self._insert(staff_access_log, [event])

    async def record_transactions(self, rows: list[dict[str, Any]]) -> None:
        await self._insert(transaction_log, rows)

    async def _insert(self, table: Table, rows: list[dict[str, Any]]) -> None:
        if self.database is None:
            await asyncio.to_thread(self._insert_local, table, rows)
            return
        # A staff audit must commit independently of the endpoint's transaction.
        async with self.database.engine.begin() as connection:
            await connection.execute(table.insert(), rows)

    def _insert_local(self, table: Table, rows: list[dict[str, Any]]) -> None:
        assert self.local is not None
        with self.local.begin() as connection:
            connection.execute(table.insert(), rows)
