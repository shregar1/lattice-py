"""Provision document storage after migration, using a dedicated one-time operator role."""

import argparse
import asyncio
import os

from repositories.storage_binding import bind_storage, storage_identity
from repositories.upload import UploadRepository
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_target, postgres_url
from utilities.storage.s3 import S3StorageUtility


async def provision(database: PostgresDatabaseUtility, storage: S3StorageUtility) -> int:
    if not await storage.ready():
        raise RuntimeError("Storage bucket unavailable")
    count = 0
    repo = UploadRepository(postgres_database=database)
    async for key, checksum in repo.committed_objects():
        if not await storage.object_exists(key):
            raise RuntimeError("Bucket is missing committed documents")
        if checksum is not None and await storage.object_sha256(key) != checksum:
            raise RuntimeError("Bucket contains different document bytes")
        count += 1
    await bind_storage(database, storage.bucket, storage.endpoint_url)
    return count


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, help="Expected database name")
    parser.add_argument("--bucket", required=True, help="Expected bucket name")
    parser.add_argument("--endpoint", help="Expected custom storage URL, omit for AWS")
    args = parser.parse_args()
    url = postgres_url(os.environ.get("DATABASE_URL", ""))
    storage = S3StorageUtility()
    if postgres_target(url).database != args.database or storage_identity(
        storage.bucket, storage.endpoint_url
    ) != storage_identity(args.bucket, args.endpoint):
        parser.error("Database or storage target differs from the expected destination")
    database = PostgresDatabaseUtility(url)
    try:
        count = await provision(database, storage)
        print(f"Storage binding confirmed for {count} documents")
    finally:
        await database.disconnect()
        await storage.close()


if __name__ == "__main__":
    asyncio.run(main())
