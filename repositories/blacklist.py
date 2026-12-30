"""Manage persistence for blacklist records.

Import BlacklistRepository from repositories.blacklist. Obtain the repository through its dependency provider.

Class:
    BlacklistRepository: Manage persistence for blacklist records.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.blacklist import BlacklistRepository
    >>> hasattr(BlacklistRepository, "COLLECTION")
    True
"""

import builtins
from typing import Any
from typing import ClassVar

from fastapi import Depends
from pydantic import ValidationError

from constants.layer.model import Model
from constants.mongo import MongoCollection
from dependencies.model import ModelDependency
from models.blacklist import Blacklist
from repositories.document import IDocumentRepository
from startup import logger


_MODEL = Depends(ModelDependency(Model.BLACKLIST))


class BlacklistRepository(IDocumentRepository):
    """Manage persistence for blacklist records.

    Attributes:
        COLLECTION (ClassVar[str]): Named value for collection.
        model (Any): Model type used to represent stored records.
        entity (str): Name used to identify the component within its layer.

    Methods:
        create_indexes() (None): Create indexes.
        list() (builtins.list[Blacklist]): List blacklist repository.
        create(entry) (None): Create blacklist repository.
        delete(entry_type, value) (bool): Delete blacklist repository.

    Example:
        >>> from repositories.blacklist import BlacklistRepository
        >>> hasattr(BlacklistRepository, "COLLECTION")
        True
    """

    COLLECTION: ClassVar[str] = MongoCollection.BLACKLIST

    def __init__(self, *args: Any, model: type[Blacklist] = _MODEL, **kwargs: Any):
        """Initialize BlacklistRepository with args, model, kwargs.

        Args:
            args (Any): Additional positional arguments.
            model (type[Blacklist]): Model type used to represent stored records.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.model = _MODEL.dependency.resolve() if model is _MODEL else model

    async def create_indexes(self) -> None:
        """Create indexes.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        collection = await self.collection()
        await collection.create_index([("type", 1), ("value", 1)], unique=True)
        await collection.create_index("expires_at", expireAfterSeconds=0)

    async def list(self) -> builtins.list[Blacklist]:
        """List blacklist repository.

        Args:
            None.

        Returns:
            builtins.list[Blacklist]: Entries returned to the caller.

        Raises:
            None.
        """
        collection = await self.collection()
        entries = []
        async for document in collection.find({}):
            try:
                entries.append(self.model.model_validate(document))
            except ValidationError:
                # One bad document must not switch off every other block.
                logger.error("Blacklist document {} is invalid", document.get("_id"))
        return entries

    async def create(self, entry: Blacklist) -> None:
        """Create blacklist repository.

        Args:
            entry (Blacklist): Entry.

        Returns:
            None.

        Raises:
            None.
        """
        collection = await self.collection()
        await collection.update_one(
            {"type": entry.type, "value": entry.value}, {"$set": entry.model_dump()}, upsert=True
        )

    async def delete(self, entry_type: str, value: str) -> bool:
        """Delete blacklist repository.

        Args:
            entry_type (str): Entry type.
            value (str): Value to process.

        Returns:
            bool: Whether the delete check succeeds.

        Raises:
            None.
        """
        entry = self.model(type=entry_type, value=value)
        collection = await self.collection()
        result = await collection.delete_one({"type": entry.type, "value": entry.value})
        return result.deleted_count > 0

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
        return "BlacklistRepository"
