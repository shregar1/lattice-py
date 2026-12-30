"""Select and construct repository implementations.

Import RepositoryFactory from factories.repository. Resolve registered implementations through the corresponding dependency.

Class:
    RepositoryFactory: Select and construct repository implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.repository import RepositoryFactory
    >>> callable(RepositoryFactory.registry)
    True
"""

from typing import Any

from abstractions.repository import RepositoryLayer
from constants.layer.repository import Repository
from factories.abstraction import IFactory
from repositories.backup import BackupRepository
from repositories.blacklist import BlacklistRepository
from repositories.local_upload import LocalDocuments
from repositories.middleware_log import MiddlewareLogRepository
from repositories.upload import UploadRepository


class RepositoryFactory(IFactory[RepositoryLayer]):
    # Add each repository here under its name in constants/layer/repository.py.
    """Select and construct repository implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to repository implementations.

    Example:
        >>> from factories.repository import RepositoryFactory
        >>> callable(RepositoryFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to repository implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Repository.MIDDLEWARE_LOG: MiddlewareLogRepository,
            Repository.LOCAL_DOCUMENTS: LocalDocuments,
            Repository.BACKUP: BackupRepository,
            Repository.UPLOAD: UploadRepository,
            Repository.BLACKLIST: BlacklistRepository,
        }
