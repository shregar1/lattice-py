"""Define the supported values for repository.

Import Repository from constants.layer.repository.

Class:
    Repository: Define the supported values for repository.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.repository import Repository
    >>> hasattr(Repository, "MIDDLEWARE_LOG")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Repository(ILayerConstant):
    """Define the supported values for repository.

    Attributes:
        MIDDLEWARE_LOG (str): Named value for middleware log.
        LOCAL_DOCUMENTS (str): Named value for local documents.
        BACKUP (str): Named value for backup.
        UPLOAD (Final[str]): Named value for upload.
        BLACKLIST (Final[str]): Named value for blacklist.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.repository import Repository
        >>> hasattr(Repository, "MIDDLEWARE_LOG")
        True
    """

    MIDDLEWARE_LOG = "MIDDLEWARE_LOG"
    LOCAL_DOCUMENTS = "LOCAL_DOCUMENTS"
    BACKUP = "BACKUP"

    # Add each repository here. The value is the name itself.
    UPLOAD: Final[str] = "UPLOAD"
    BLACKLIST: Final[str] = "BLACKLIST"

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
