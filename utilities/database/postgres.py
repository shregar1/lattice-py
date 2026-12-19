from typing import Any

import asyncpg

from utilities.database.abstraction import IDatabaseUtility
from utilities.env import first_env


class PostgresDatabaseUtility(IDatabaseUtility):
    def __init__(
        self,
        url: str | None = None,
        pool_min_size: int = 1,
        pool_max_size: int = 10,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.url = url or first_env("DATABASE_URL")
        self.pool_min_size = pool_min_size
        self.pool_max_size = pool_max_size
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> asyncpg.Pool:
        if self._pool is None:
            self._pool = await asyncpg.create_pool(
                self.url, min_size=self.pool_min_size, max_size=self.pool_max_size
            )
        return self._pool

    async def disconnect(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None

    @property
    def pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise RuntimeError("Call connect() before using the database")
        return self._pool

    async def fetch(self, query: str, *args: Any) -> list[asyncpg.Record]:
        return await self.pool.fetch(query, *args)

    async def fetch_one(self, query: str, *args: Any) -> asyncpg.Record | None:
        return await self.pool.fetchrow(query, *args)

    async def execute(self, query: str, *args: Any) -> str:
        return await self.pool.execute(query, *args)

    @property
    def entity(self) -> str:
        return type(self).__name__
