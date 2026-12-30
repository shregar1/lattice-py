"""Define the shared document repository contract.

Import IDocumentRepository from repositories.document. Obtain the repository through its dependency provider.

Class:
    IDocumentRepository: Define the shared document repository contract.

Method:
    None.

Var:
    None.

Example:
    >>> from repositories.document import IDocumentRepository
    >>> "COLLECTION" in IDocumentRepository.__annotations__
    True
"""

from abc import ABC
from typing import Any, ClassVar

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from repositories.abstraction import IRepository
from utilities.database.mongo import MongoDatabaseUtility


# For a collection in MongoDB. IRepository is for a table.
class IDocumentRepository(IRepository, ABC):
    """Define the shared document repository contract.

    Attributes:
        COLLECTION (ClassVar[str]): Named value for collection.
        mongo_database (bool): Mongo database.

    Methods:
        collection() (Any): Return collection for IDocumentRepository.

    Example:
        >>> from repositories.document import IDocumentRepository
        >>> "COLLECTION" in IDocumentRepository.__annotations__
        True
    """

    COLLECTION: ClassVar[str]

    def __init__(self, mongo_database: MongoDatabaseUtility | None = None, *args: Any, **kwargs: Any) -> None:
        """Initialize IDocumentRepository with mongo_database, args, kwargs.

        Args:
            mongo_database (MongoDatabaseUtility | None): Mongo database.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.mongo_database = mongo_database or UtilityDependency(Utility.MONGO_DATABASE).resolve()

    async def collection(self) -> Any:
        """Return collection for IDocumentRepository.

        Args:
            None.

        Returns:
            Any: Collection result for IDocumentRepository.

        Raises:
            None.
        """
        await self.mongo_database.connect()
        return self.mongo_database.get_collection(self.COLLECTION)
