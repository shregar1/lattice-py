import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from contextvars import ContextVar
from functools import lru_cache
from typing import Any, NamedTuple

from sqlalchemy import Executable, RowMapping, make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from utilities.database.abstraction import IDatabaseUtility
from utilities.env import EnvUtility, first_env


class _Timeouts(NamedTuple):
    pool_seconds: int
    connect_seconds: int
    statement_ms: int
    lock_ms: int

    @classmethod
    def from_env(cls) -> "_Timeouts":
        env = EnvUtility()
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
    def __init__(
        self,
        url: str | None = None,
        pool_size: int = 5,
        max_overflow: int = 5,
        *args: Any,
        **kwargs: Any,
    ) -> None:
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
        if not self.url:
            raise RuntimeError("DATABASE_URL is not set")
        return _engine(self.url, self.pool_size, self.max_overflow, self._timeouts)

    async def disconnect(self) -> None:
        if self.url:
            await self.engine.dispose()

    @property
    def current_connection(self) -> AsyncConnection | None:
        # Child tasks inherit context variables. They need their own connection.
        active = self._active.get()
        return active[1] if active is not None and active[0] is asyncio.current_task() else None

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncConnection]:
        """Commit at the service boundary. Nested operations use savepoints on its connection."""
        current = self.current_connection
        if current is not None:
            async with current.begin_nested():
                yield current
            return
        task = asyncio.current_task()
        if task is None:
            raise RuntimeError("A PostgreSQL transaction requires an asyncio task")
        async with self.engine.begin() as connection:
            token = self._active.set((task, connection))
            try:
                yield connection
            finally:
                self._active.reset(token)

    async def fetch(self, query: Executable) -> list[RowMapping]:
        async with self.transaction() as connection:
            return list((await connection.execute(query)).mappings())

    async def fetch_one(self, query: Executable) -> RowMapping | None:
        async with self.transaction() as connection:
            return (await connection.execute(query)).mappings().first()

    # The number of rows changed.
    async def execute(self, query: Executable) -> int:
        async with self.transaction() as connection:
            return (await connection.execute(query)).rowcount

    @property
    def entity(self) -> str:
        return type(self).__name__
