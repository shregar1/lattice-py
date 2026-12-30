from typing import Any

from pymongo import AsyncMongoClient

from constants.mongo import MongoSetting
from utilities.database.abstraction import IDatabaseUtility
from utilities.env import first_env


class MongoDatabaseUtility(IDatabaseUtility):
    def __init__(
        self, url: str | None = None, database: str | None = None, *args: Any, **kwargs: Any
    ) -> None:
        super().__init__(*args, **kwargs)
        self.url = url or first_env(MongoSetting.URL)
        self.database = database or first_env(MongoSetting.DATABASE, default=MongoSetting.DEFAULT_DATABASE)
        self._client: AsyncMongoClient | None = None

    async def connect(self) -> AsyncMongoClient:
        if self._client is None:
            self._client = AsyncMongoClient(
                self.url,
                serverSelectionTimeoutMS=MongoSetting.TIMEOUT_MS,
                socketTimeoutMS=MongoSetting.TIMEOUT_MS,
                tz_aware=True,
            )
        return self._client

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.close()
            self._client = None

    def get_collection(self, name: str) -> Any:
        if self._client is None:
            raise RuntimeError("Call connect() before using the database")
        return self._client[self.database][name]

    @property
    def entity(self) -> str:
        return type(self).__name__
