"""Define the supported values for DB limit.

Import DBLimit from constants.db.limit.

Class:
    DBLimit: Define the supported values for DB limit.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.db.limit import DBLimit
    >>> hasattr(DBLimit, "HASH")
    True
"""

from typing import Final

from constants.db.abstraction import IDBConstant


# The most a column holds. Give the tables the same limits in their migrations.
class DBLimit(IDBConstant):
    # Text, in characters
    """Define the supported values for DB limit.

    Attributes:
        HASH (Final[int]): Named value for hash.
        CODE (Final[int]): Named value for code.
        EMAIL (Final[int]): Named value for email.
        NAME (Final[int]): Named value for name.
        PATH (Final[int]): Named value for path.
        URL (Final[int]): Named value for url.
        PARAGRAPH (Final[int]): Named value for paragraph.
        ARTICLE (Final[int]): Named value for article.
        PAYLOAD (Final[int]): Named value for payload.
        MONEY (Final[int]): Named value for money.

    Methods:
        None.

    Example:
        >>> from constants.db.limit import DBLimit
        >>> hasattr(DBLimit, "HASH")
        True
    """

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
