from typing import Final

from constants.db.abstraction import IDBConstant


# The most a column holds. Give the tables the same limits in their migrations.
class DBLimit(IDBConstant):
    # Text, in characters
    HASH: Final[int] = 64
    CODE: Final[int] = 128
    EMAIL: Final[int] = 254
    NAME: Final[int] = 255
    PATH: Final[int] = 1024
    URL: Final[int] = 2048
    # Notes, messages and short descriptions
    PARAGRAPH: Final[int] = 5_000
    ARTICLE: Final[int] = 20_000
    # Bodies of emails and webhooks
    PAYLOAD: Final[int] = 1_000_000

    MONEY: Final[int] = 10**15
