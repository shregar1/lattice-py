"""Audit PostgreSQL upload metadata against a single configured S3 bucket."""

import argparse
import asyncio
import os
from contextlib import AsyncExitStack

from dotenv import load_dotenv

from repositories.storage_binding import require_binding
from repositories.upload import UploadRepository
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_url
from utilities.metrics import increment
from utilities.storage.s3 import S3StorageUtility


async def reconcile(repo: UploadRepository, storage: S3StorageUtility, *, apply: bool = False) -> int:
    """Audit committed objects before claiming stale attempts for optional cleanup."""
    bucket = storage.bucket
    if not bucket or not bucket.strip():
        raise RuntimeError("Storage bucket unavailable")
    await require_binding(repo.postgres_database, bucket, storage.endpoint_url)
    if not await storage.ready():
        raise RuntimeError("Storage bucket unavailable")
    missing = corrupted = legacy = pending = cleared = 0
    async for key, checksum in repo.committed_objects():
        if not await storage.object_exists(key):
            missing += 1
            print(f"missing-object {key}")
        elif checksum is None:
            legacy += 1
        elif await storage.object_sha256(key) != checksum:
            corrupted += 1
            print(f"checksum-mismatch {key}")
    # Preserve all reservations until an operator investigates any discrepancy.
    async for key in repo.stale_keys(bucket):
        if not apply or missing or corrupted:
            pending += 1
            state = "object-present" if await storage.object_exists(key) else "object-absent"
            print(f"stale-candidate {key} {state}")
            continue
        try:
            async with repo.claim_cleanup(bucket, key) as claimed:
                if not claimed:
                    print(f"skipped {key}")
                    continue
                if await storage.object_exists(key) and not await storage.delete_object(key):
                    raise RuntimeError("Storage refused deletion")
        except Exception:
            increment("upload_cleanup_failures")
            raise
        cleared += 1
        print(f"cleared-attempt {key}")
    print(f"missing={missing} corrupted={corrupted} legacy={legacy} pending={pending} cleared={cleared}")
    return int(bool(missing or corrupted or pending))


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="Clean up uncommitted, inactive attempts older than 24 hours."
    )
    options = parser.parse_args()
    load_dotenv()
    async with AsyncExitStack() as stack:
        url = os.getenv("DATABASE_URL")
        if not url:
            raise RuntimeError("Set DATABASE_URL before reconciling uploads")
        database = PostgresDatabaseUtility(postgres_url(url))
        stack.push_async_callback(database.disconnect)
        storage = S3StorageUtility()
        stack.push_async_callback(storage.close)
        return await reconcile(UploadRepository(postgres_database=database), storage, apply=options.apply)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
