from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Any

from sqlalchemy import Executable, RowMapping, make_url
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from utilities.database.abstraction import IDatabaseUtility
from utilities.env import first_env


# Every repository shares one pool of connections for a database.
@lru_cache
def _engine(url: str, pool_size: int, max_overflow: int) -> AsyncEngine:
    address = make_url(url).set(drivername="postgresql+asyncpg")
    # Hosted databases put sslmode in the URL; asyncpg calls it ssl.
    sslmode = address.query.get("sslmode")
    if sslmode:
        address = address.difference_update_query(["sslmode"]).update_query_dict({"ssl": sslmode})
    return create_async_engine(
        address,
        pool_size=pool_size,
        max_overflow=max_overflow,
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

    @property
    def engine(self) -> AsyncEngine:
        if not self.url:
            raise RuntimeError("DATABASE_URL is not set")
        return _engine(self.url, self.pool_size, self.max_overflow)

    async def disconnect(self) -> None:
        if self.url:
            await self.engine.dispose()

    # Saved when the block ends, undone if it raises.
    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncConnection]:
        async with self.engine.begin() as connection:
            yield connection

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
