from typing import Any

from factories.abstraction import IFactory
from utilities.database import IDatabaseUtility, MongoDatabaseUtility, PostgresDatabaseUtility


class DatabaseFactory(IFactory[IDatabaseUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "mongo": MongoDatabaseUtility,
            "postgres": PostgresDatabaseUtility,
        }
