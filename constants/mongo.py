from typing import Final

from constants.abstraction import IConstant


class MongoCollection(IConstant):
    BLACKLIST: Final[str] = "blacklist"
    CONFIG: Final[str] = "config"

    @property
    def entity(self) -> str:
        return "MongoCollection"


class MongoSetting(IConstant):
    URL: Final[str] = "MONGO_URL"
    DATABASE: Final[str] = "MONGO_DATABASE"
    DEFAULT_DATABASE: Final[str] = "lattice"
    TIMEOUT_MS: Final[int] = 5000

    @property
    def entity(self) -> str:
        return "MongoSetting"
