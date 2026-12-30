"""Define mongo constants types.

Import MongoCollection, MongoSetting from constants.mongo.

Class:
    MongoCollection: Define the supported values for mongo collection.
    MongoSetting: Define the supported values for mongo setting.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.mongo import MongoCollection
    >>> hasattr(MongoCollection, "BLACKLIST")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class MongoCollection(IConstant):
    """Define the supported values for mongo collection.

    Attributes:
        BLACKLIST (Final[str]): Named value for blacklist.
        CONFIG (Final[str]): Named value for config.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.mongo import MongoCollection
        >>> hasattr(MongoCollection, "BLACKLIST")
        True
    """

    BLACKLIST: Final[str] = "blacklist"
    CONFIG: Final[str] = "config"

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
        return "MongoCollection"


class MongoSetting(IConstant):
    """Define the supported values for mongo setting.

    Attributes:
        URL (Final[str]): Named value for url.
        DATABASE (Final[str]): Named value for database.
        DEFAULT_DATABASE (Final[str]): Named value for default database.
        TIMEOUT_MS (Final[int]): Named value for timeout ms.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.mongo import MongoSetting
        >>> hasattr(MongoSetting, "URL")
        True
    """

    URL: Final[str] = "MONGO_URL"
    DATABASE: Final[str] = "MONGO_DATABASE"
    DEFAULT_DATABASE: Final[str] = "lattice"
    TIMEOUT_MS: Final[int] = 5000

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
        return "MongoSetting"
