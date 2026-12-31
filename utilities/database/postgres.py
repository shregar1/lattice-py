"""Provide reusable postgres database operations.

Import PostgresDatabaseUtility from utilities.database.postgres.

Class:
    PostgresDatabaseUtility: Provide reusable postgres database operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.database.postgres import PostgresDatabaseUtility
    >>> callable(PostgresDatabaseUtility.disconnect)
    True
"""

import asyncio
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from contextvars import ContextVar
from functools import lru_cache
from typing import Any, NamedTuple

from sqlalchemy import Executable, RowMapping, make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.database.abstraction import IDatabaseUtility
from utilities.env import first_env
from utilities.performance import measure


class _Timeouts(NamedTuple):
    """Define timeouts behavior for NamedTuple.

    Attributes:
        pool_seconds (int): Pool seconds.
        connect_seconds (int): Connect seconds.
        statement_ms (int): Statement ms.
        lock_ms (int): Lock ms.

    Methods:
        from_env() ('_Timeouts'): Load _Timeouts settings from the environment.

    Example:
        None.
    """

    pool_seconds: int
    connect_seconds: int
    statement_ms: int
    lock_ms: int

    @classmethod
    def from_env(cls) -> "_Timeouts":
        """Load _Timeouts settings from the environment.

        Args:
            None.

        Returns:
            '_Timeouts': Values returned to the caller.

        Raises:
            ValueError: PostgreSQL timeouts must be positive.
        """
        env = UtilityDependency(Utility.ENV).resolve()
        values = cls(
            env.get_int("POSTGRES_POOL_TIMEOUT_SECONDS", 5),
            env.get_int("POSTGRES_CONNECT_TIMEOUT_SECONDS", 5),
            env.get_int("POSTGRES_STATEMENT_TIMEOUT_MS", 15000),
            env.get_int("POSTGRES_LOCK_TIMEOUT_MS", 3000),
        )
        if min(values) <= 0:
            raise ValueError("PostgreSQL timeouts must be positive")
        return values


# Every repository shares one pool of connections for a database.
@lru_cache
def _engine(url: str, pool_size: int, max_overflow: int, limits: _Timeouts) -> AsyncEngine:
    """Return engine.

    Args:
        url (str): Destination or resource address.
        pool_size (int): Pool size.
        max_overflow (int): Max overflow.
        limits (_Timeouts): Limits.

    Returns:
        AsyncEngine: Engine result.

    Raises:
        None.
    """
    address = make_url(url).set(drivername="postgresql+asyncpg")
    # Hosted databases put sslmode in the URL; asyncpg calls it ssl.
    sslmode = address.query.get("sslmode")
    if sslmode:
        address = address.difference_update_query(["sslmode"]).update_query_dict({"ssl": sslmode})
    return create_async_engine(
        address,
        pool_size=pool_size,
        max_overflow=max_overflow,
        pool_timeout=limits.pool_seconds,
        connect_args={
            "timeout": limits.connect_seconds,
            "command_timeout": limits.statement_ms / 1000 + 5,
            "server_settings": {
                "statement_timeout": str(limits.statement_ms),
                "lock_timeout": str(limits.lock_ms),
            },
        },
        pool_pre_ping=True,
        hide_parameters=True,
    )


class PostgresDatabaseUtility(IDatabaseUtility):
    """Provide reusable postgres database operations.

    Attributes:
        url (bool): Destination or resource address.
        pool_size (int): Pool size.
        max_overflow (int): Max overflow.
        engine (AsyncEngine): Engine.
        current_connection (AsyncConnection | None): Current connection.
        entity (str): Name used to identify the component within its layer.

    Methods:
        disconnect() (None): Process disconnect for PostgresDatabaseUtility.
        transaction() (AsyncIterator[AsyncConnection]): Commit at the service boundary. Nested operations use savepoints on its connection.
        fetch(query) (list[RowMapping]): Fetch postgres database utility.
        fetch_one(query) (RowMapping | None): Fetch one.
        execute(query) (int): Run the postgres database utility operation.

    Example:
        >>> from utilities.database.postgres import PostgresDatabaseUtility
        >>> callable(PostgresDatabaseUtility.disconnect)
        True
    """

    def __init__(
        self,
        url: str | None = None,
        pool_size: int = 5,
        max_overflow: int = 5,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize PostgresDatabaseUtility.

        Args:
            url (str | None): Destination or resource address.
            pool_size (int): Pool size.
            max_overflow (int): Max overflow.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.url = url or first_env("DATABASE_URL")
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self._timeouts = _Timeouts.from_env()
        self._active: ContextVar[tuple[asyncio.Task[Any], AsyncConnection] | None] = ContextVar(
            "postgres_transaction", default=None
        )

    @property
    def engine(self) -> AsyncEngine:
        """Return engine for PostgresDatabaseUtility.

        Args:
            None.

        Returns:
            AsyncEngine: Engine result for PostgresDatabaseUtility.

        Raises:
            RuntimeError: DATABASE_URL is not set.
        """
        if not self.url:
            raise RuntimeError("DATABASE_URL is not set")
        return _engine(self.url, self.pool_size, self.max_overflow, self._timeouts)

    async def disconnect(self) -> None:
        """Process disconnect for PostgresDatabaseUtility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self.url:
            await self.engine.dispose()

    @property
    def current_connection(self) -> AsyncConnection | None:
        # Child tasks inherit context variables. They need their own connection.
        """Return current connection for PostgresDatabaseUtility.

        Args:
            None.

        Returns:
            AsyncConnection | None: Current connection result for PostgresDatabaseUtility.

        Raises:
            None.
        """
        active = self._active.get()
        return active[1] if active is not None and active[0] is asyncio.current_task() else None

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncConnection]:
        """Commit at the service boundary. Nested operations use savepoints on its connection.

        Args:
            None.

        Returns:
            AsyncIterator[AsyncConnection]: Values yielded during transaction.

        Raises:
            RuntimeError: A PostgreSQL transaction requires an asyncio task.
        """
        current = self.current_connection
        if current is not None:
            async with current.begin_nested():
                yield current
            return
        task = asyncio.current_task()
        if task is None:
            raise RuntimeError("A PostgreSQL transaction requires an asyncio task")
        async with AsyncExitStack() as stack:
            with measure("db_checkout"):
                connection = await stack.enter_async_context(self.engine.begin())
            token = self._active.set((task, connection))
            try:
                yield connection
            finally:
                self._active.reset(token)

    async def fetch(self, query: Executable) -> list[RowMapping]:
        """Fetch postgres database utility.

        Args:
            query (Executable): Query.

        Returns:
            list[RowMapping]: Fetch result for PostgresDatabaseUtility.

        Raises:
            None.
        """
        async with self.transaction() as connection:
            with measure("db_query"):
                return list((await connection.execute(query)).mappings())

    async def fetch_one(self, query: Executable) -> RowMapping | None:
        """Fetch one.

        Args:
            query (Executable): Query.

        Returns:
            RowMapping | None: Fetch one result for PostgresDatabaseUtility.

        Raises:
            None.
        """
        async with self.transaction() as connection:
            with measure("db_query"):
                return (await connection.execute(query)).mappings().first()

    # The number of rows changed.
    async def execute(self, query: Executable) -> int:
        """Run the postgres database utility operation.

        Args:
            query (Executable): Query.

        Returns:
            int: Outcome of the postgres database utility operation.

        Raises:
            None.
        """
        async with self.transaction() as connection:
            with measure("db_query"):
                return (await connection.execute(query)).rowcount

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
        return type(self).__name__
