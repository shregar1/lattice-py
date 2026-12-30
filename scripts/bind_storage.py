"""Provision document storage after migration, using a dedicated one-time operator role.

Run python -m scripts.bind_storage from the repository root.

Class:
    None.

Method:
    provision(database, storage) (int): Provision bind storage.
    main() (None): Run the bind storage command using the supplied command-line options.

Var:
    None.

Example:
    >>> from scripts.bind_storage import provision
    >>> from inspect import signature
    >>> 'database' in signature(provision).parameters
    True
"""

import argparse
import asyncio
import os

from constants.layer.repository import Repository
from constants.layer.utility import Utility
from dependencies.repository import RepositoryDependency
from dependencies.utility import UtilityDependency
from repositories.storage_binding import bind_storage, storage_identity
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_target, postgres_url
from utilities.storage.s3 import S3StorageUtility


async def provision(database: PostgresDatabaseUtility, storage: S3StorageUtility) -> int:
    """Provision bind storage.

    Args:
        database (PostgresDatabaseUtility): Database used by this operation.
        storage (S3StorageUtility): Backend responsible for reading and writing data.

    Returns:
        int: Count returned to the caller.

    Raises:
        RuntimeError: Storage bucket unavailable. Bucket is missing committed documents. Bucket contains different document bytes.
    """
    if not await storage.ready():
        raise RuntimeError("Storage bucket unavailable")
    count = 0
    repo = RepositoryDependency(Repository.UPLOAD).resolve(postgres_database=database)
    async for key, checksum in repo.committed_objects():
        if not await storage.object_exists(key):
            raise RuntimeError("Bucket is missing committed documents")
        if checksum is not None and await storage.object_sha256(key) != checksum:
            raise RuntimeError("Bucket contains different document bytes")
        count += 1
    await bind_storage(database, storage.bucket, storage.endpoint_url)
    return count


async def main() -> None:
    """Run the bind storage command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--database", required=True, help="Expected database name")
    parser.add_argument("--bucket", required=True, help="Expected bucket name")
    parser.add_argument("--endpoint", help="Expected custom storage URL, omit for AWS")
    args = parser.parse_args()
    url = postgres_url(os.environ.get("DATABASE_URL", ""))
    storage = UtilityDependency(Utility.STORAGE_S3).resolve()
    if postgres_target(url).database != args.database or storage_identity(
        storage.bucket, storage.endpoint_url
    ) != storage_identity(args.bucket, args.endpoint):
        parser.error("Database or storage target differs from the expected destination")
    database = UtilityDependency(Utility.POSTGRES_DATABASE).resolve(url)
    try:
        count = await provision(database, storage)
        print(f"Storage binding confirmed for {count} documents")
    finally:
        await database.disconnect()
        await storage.close()


if __name__ == "__main__":
    asyncio.run(main())
