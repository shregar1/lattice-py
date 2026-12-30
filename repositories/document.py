from abc import ABC
from typing import Any, ClassVar

from repositories.abstraction import IRepository
from utilities.database.mongo import MongoDatabaseUtility


# For a collection in MongoDB. IRepository is for a table.
class IDocumentRepository(IRepository, ABC):
    COLLECTION: ClassVar[str]

    def __init__(self, mongo_database: MongoDatabaseUtility | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.mongo_database = mongo_database or MongoDatabaseUtility()

    async def collection(self) -> Any:
        await self.mongo_database.connect()
        return self.mongo_database.get_collection(self.COLLECTION)
