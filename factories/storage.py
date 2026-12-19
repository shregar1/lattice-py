from typing import Any

from factories.abstraction import IFactory
from utilities.storage import IStorageUtility, S3StorageUtility


class StorageFactory(IFactory[IStorageUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "s3": S3StorageUtility,
        }
