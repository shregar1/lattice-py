import builtins
from typing import ClassVar

from pydantic import ValidationError

from constants.mongo import MongoCollection
from models.blacklist import Blacklist
from repositories.document import IDocumentRepository
from startup import logger


class BlacklistRepository(IDocumentRepository):
    COLLECTION: ClassVar[str] = MongoCollection.BLACKLIST

    async def create_indexes(self) -> None:
        collection = await self.collection()
        await collection.create_index([("type", 1), ("value", 1)], unique=True)
        await collection.create_index("expires_at", expireAfterSeconds=0)

    async def list(self) -> builtins.list[Blacklist]:
        collection = await self.collection()
        entries = []
        async for document in collection.find({}):
            try:
                entries.append(Blacklist.model_validate(document))
            except ValidationError:
                # One bad document must not switch off every other block.
                logger.error("Blacklist document {} is invalid", document.get("_id"))
        return entries

    async def create(self, entry: Blacklist) -> None:
        collection = await self.collection()
        await collection.update_one(
            {"type": entry.type, "value": entry.value}, {"$set": entry.model_dump()}, upsert=True
        )

    async def delete(self, entry_type: str, value: str) -> bool:
        entry = Blacklist(type=entry_type, value=value)
        collection = await self.collection()
        result = await collection.delete_one({"type": entry.type, "value": entry.value})
        return result.deleted_count > 0

    @property
    def entity(self) -> str:
        return "BlacklistRepository"
