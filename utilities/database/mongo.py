"""Provide reusable mongo database operations.

Import MongoDatabaseUtility from utilities.database.mongo.

Class:
    MongoDatabaseUtility: Provide reusable mongo database operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.database.mongo import MongoDatabaseUtility
    >>> callable(MongoDatabaseUtility.connect)
    True
"""

from typing import Any

from pymongo import AsyncMongoClient

from constants.mongo import MongoSetting
from utilities.database.abstraction import IDatabaseUtility
from utilities.env import first_env


class MongoDatabaseUtility(IDatabaseUtility):
    """Provide reusable mongo database operations.

    Attributes:
        url (bool): Destination or resource address.
        database (bool): Database used by this operation.
        entity (str): Name used to identify the component within its layer.

    Methods:
        connect() (AsyncMongoClient): Connect mongo database utility.
        disconnect() (None): Process disconnect for MongoDatabaseUtility.
        get_collection(name) (Any): Get collection.

    Example:
        >>> from utilities.database.mongo import MongoDatabaseUtility
        >>> callable(MongoDatabaseUtility.connect)
        True
    """

    def __init__(
        self, url: str | None = None, database: str | None = None, *args: Any, **kwargs: Any
    ) -> None:
        """Initialize MongoDatabaseUtility.

        Args:
            url (str | None): Destination or resource address.
            database (str | None): Database used by this operation.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.url = url or first_env(MongoSetting.URL)
        self.database = database or first_env(MongoSetting.DATABASE, default=MongoSetting.DEFAULT_DATABASE)
        self._client: AsyncMongoClient | None = None

    async def connect(self) -> AsyncMongoClient:
        """Connect mongo database utility.

        Args:
            None.

        Returns:
            AsyncMongoClient: Client returned to the caller.

        Raises:
            None.
        """
        if self._client is None:
            self._client = AsyncMongoClient(
                self.url,
                serverSelectionTimeoutMS=MongoSetting.TIMEOUT_MS,
                socketTimeoutMS=MongoSetting.TIMEOUT_MS,
                tz_aware=True,
            )
        return self._client

    async def disconnect(self) -> None:
        """Process disconnect for MongoDatabaseUtility.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._client is not None:
            await self._client.close()
            self._client = None

    def get_collection(self, name: str) -> Any:
        """Get collection.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            Any: Collection returned to the caller.

        Raises:
            RuntimeError: Call connect() before using the database.
        """
        if self._client is None:
            raise RuntimeError("Call connect() before using the database")
        return self._client[self.database][name]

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
