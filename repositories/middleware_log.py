"""Manage persistence for middleware log records.

Import MiddlewareLogRepository from repositories.middleware_log. Obtain the repository through its dependency provider.

Class:
    MiddlewareLogRepository: Manage persistence for middleware log records.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.middleware_log import MiddlewareLogRepository
    >>> callable(MiddlewareLogRepository.initialize)
    True
"""

import asyncio
from pathlib import Path
from typing import Any

from fastapi import Depends
from sqlalchemy import Engine, Table, URL, create_engine, text
from sqlalchemy.pool import NullPool

from constants.layer.model import Model
from dependencies.model import ModelDependency
from repositories.abstraction import IRepository
from utilities.database.postgres import PostgresDatabaseUtility


_TRANSACTIONS = Depends(ModelDependency(Model.TRANSACTION_LOG))
_STAFF = Depends(ModelDependency(Model.STAFF_ACCESS_LOG))


class MiddlewareLogRepository(IRepository):
    """Manage persistence for middleware log records.

    Attributes:
        transactions (Any): Transactions.
        staff (Any): Staff.
        database (PostgresDatabaseUtility | None): Database used by this operation.
        directory (Path): Directory.
        local (Engine | None): Local.

    Methods:
        initialize() (None): Initialize middleware log repository.
        ready() (bool): Return ready for MiddlewareLogRepository.
        record_staff_access(event) (None): Record staff access.
        record_transactions(rows) (None): Record transactions.

    Example:
        >>> from repositories.middleware_log import MiddlewareLogRepository
        >>> callable(MiddlewareLogRepository.initialize)
        True
    """

    def __init__(
        self,
        database: PostgresDatabaseUtility | None,
        directory: Path,
        *,
        transactions: Table = _TRANSACTIONS,
        staff: Table = _STAFF,
    ) -> None:
        """Initialize MiddlewareLogRepository.

        Args:
            database (PostgresDatabaseUtility | None): Database used by this operation.
            directory (Path): Directory.
            transactions (Table): Transactions.
            staff (Table): Staff.

        Returns:
            None.

        Raises:
            None.
        """
        self.transactions = (
            _TRANSACTIONS.dependency.resolve() if transactions is _TRANSACTIONS else transactions
        )
        self.staff = _STAFF.dependency.resolve() if staff is _STAFF else staff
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
        """Initialize middleware log repository.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self.local is not None:
            self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            (self.directory / "middleware.sqlite3").touch(mode=0o600, exist_ok=True)
            for table in (self.transactions, self.staff):
                await asyncio.to_thread(table.create, self.local, checkfirst=True)

    async def ready(self) -> bool:
        """Return ready for MiddlewareLogRepository.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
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
        """Return local ready for MiddlewareLogRepository.

        Args:
            None.

        Returns:
            bool: Whether the local ready check succeeds.

        Raises:
            None.
        """
        assert self.local is not None
        with self.local.connect() as connection:
            for table in (self.transactions, self.staff):
                connection.execute(table.select().limit(0))
        return True

    async def record_staff_access(self, event: dict[str, Any]) -> None:
        """Record staff access.

        Args:
            event (dict[str, Any]): Event.

        Returns:
            None.

        Raises:
            None.
        """
        await self._insert(self.staff, [event])

    async def record_transactions(self, rows: list[dict[str, Any]]) -> None:
        """Record transactions.

        Args:
            rows (list[dict[str, Any]]): Rows returned or counted by the query.

        Returns:
            None.

        Raises:
            None.
        """
        await self._insert(self.transactions, rows)

    async def _insert(self, table: Table, rows: list[dict[str, Any]]) -> None:
        """Insert middleware log repository.

        Args:
            table (Table): Table.
            rows (list[dict[str, Any]]): Rows returned or counted by the query.

        Returns:
            None.

        Raises:
            None.
        """
        if self.database is None:
            await asyncio.to_thread(self._insert_local, table, rows)
            return
        # A staff audit must commit independently of the endpoint's transaction.
        async with self.database.engine.begin() as connection:
            await connection.execute(table.insert(), rows)

    def _insert_local(self, table: Table, rows: list[dict[str, Any]]) -> None:
        """Insert local.

        Args:
            table (Table): Table.
            rows (list[dict[str, Any]]): Rows returned or counted by the query.

        Returns:
            None.

        Raises:
            None.
        """
        assert self.local is not None
        with self.local.begin() as connection:
            connection.execute(table.insert(), rows)
