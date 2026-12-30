from typing import Any

from abstractions.repository import RepositoryLayer
from constants.layer.repository import Repository
from factories.abstraction import IFactory
from repositories.blacklist import BlacklistRepository
from repositories.upload import UploadRepository


class RepositoryFactory(IFactory[RepositoryLayer]):
    # Add each repository here under its name in constants/layer/repository.py.
    def registry(self) -> dict[str, type[Any]]:
        return {
            Repository.UPLOAD: UploadRepository,
            Repository.BLACKLIST: BlacklistRepository,
        }
