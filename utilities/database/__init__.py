"""Expose the public interface of utilities.database.

Import shared names from utilities.database and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.database.
    mongo.py: Provide reusable mongo database operations.
    postgres.py: Provide reusable postgres database operations.
    target.py: Restrict deployment and recovery to one unambiguous PostgreSQL destination.

Example:
    >>> from utilities.database import MongoDatabaseUtility
    >>> MongoDatabaseUtility is not None
    True
"""

from utilities.database.abstraction import IDatabaseUtility
from utilities.database.mongo import MongoDatabaseUtility
from utilities.database.postgres import PostgresDatabaseUtility

__all__ = [
    "IDatabaseUtility",
    "MongoDatabaseUtility",
    "PostgresDatabaseUtility",
]
