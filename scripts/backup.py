"""Snapshot, verify or recover the document database and its immutable S3 objects.

Run python -m scripts.backup from the repository root.

Class:
    None.

Method:
    digest(stream, destination=None) (tuple[int, str]): Return digest.
    file_digest(path) (tuple[int, str]): Return file digest.
    object_path(root, key) (Path): Return object path.
    create(root, url, bucket, client, *, endpoint_url=None) (None): Create backup.
    verify(root) (dict[str, Any]): Verify backup.
    restore(root, url, bucket, client, *, endpoint_url=None) (None): Restore backup.
    main() (None): Run the backup command using the supplied command-line options.

Var:
    BLOCK (Any): Named value for block.
    SCHEMA_ONLY (tuple): Named value for schema only.
    TABLES (tuple): Named value for tables.

Example:
    >>> from scripts.backup import digest
    >>> from inspect import signature
    >>> 'stream' in signature(digest).parameters
    True
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryFile
from typing import Any, BinaryIO

from dotenv import load_dotenv
from sqlalchemy import make_url

from constants.layer.repository import Repository
from constants.layer.utility import Utility
from dependencies.repository import RepositoryDependency
from dependencies.utility import UtilityDependency
from migrations import checksums, migrate
from repositories.storage_binding import bind_storage, storage_identity
from utilities.database.target import postgres_target, postgres_url

BLOCK = 1024 * 1024
SCHEMA_ONLY = ("upload_attempt", "lattice_storage")
TABLES = (
    "document",
    "document_id_seq",
    "lattice_migrations",
    "transaction_log",
    "staff_access_log",
    *SCHEMA_ONLY,
)


def digest(stream: BinaryIO, destination: BinaryIO | None = None) -> tuple[int, str]:
    """Return digest.

    Args:
        stream (BinaryIO): Stream.
        destination (BinaryIO | None): Destination.

    Returns:
        tuple[int, str]: Digest result.

    Raises:
        None.
    """
    checksum = hashlib.sha256()
    total = 0
    while block := stream.read(BLOCK):
        if destination is not None:
            destination.write(block)
        checksum.update(block)
        total += len(block)
    return total, checksum.hexdigest()


def file_digest(path: Path) -> tuple[int, str]:
    """Return file digest.

    Args:
        path (Path): Location of the target resource.

    Returns:
        tuple[int, str]: File digest result.

    Raises:
        ValueError: Expected a regular backup file at path.name.
    """
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular backup file at {path.name}")
    with path.open("rb") as stream:
        return digest(stream)


def object_path(root: Path, key: str) -> Path:
    """Return object path.

    Args:
        root (Path): Base directory for related files.
        key (str): Lookup key for the requested entry.

    Returns:
        Path: Object path result.

    Raises:
        None.
    """
    return root / "objects" / hashlib.sha256(key.encode()).hexdigest()


async def _pg(url: str, *command: str, output: BinaryIO | None = None) -> None:
    # Never pass credentials on argv or inherit unrelated PG* connection settings.
    """Process pg.

    Args:
        url (str): Destination or resource address.
        command (str): Command.
        output (BinaryIO | None): Output.

    Returns:
        None.

    Raises:
        RuntimeError: Command[0] failed.
    """
    target = postgres_target(url)
    parsed = make_url(url)
    env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "TMPDIR") if k in os.environ}
    for key, value in {
        "PGDATABASE": target.database,
        "PGHOST": target.host,
        "PGPORT": target.port,
        "PGUSER": parsed.username,
        "PGPASSWORD": parsed.password,
        "PGSSLMODE": parsed.query.get("sslmode", parsed.query.get("ssl")),
        "PGCONNECT_TIMEOUT": 10,
    }.items():
        if value is not None:
            env[key] = str(value)
    process = await asyncio.create_subprocess_exec(*command, env=env, stdout=output)
    try:
        if await process.wait():
            raise RuntimeError(f"{command[0]} failed")
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()


def _download(client: Any, bucket: str, key: str, target: Path | None = None) -> tuple[int, str]:
    """Download backup.

    Args:
        client (Any): Client used to communicate with the underlying service.
        bucket (str): Object storage bucket.
        key (str): Lookup key for the requested entry.
        target (Path | None): Target.

    Returns:
        tuple[int, str]: Download result.

    Raises:
        None.
    """
    with closing(client.get_object(Bucket=bucket, Key=key)["Body"]) as source:
        if target is None:
            return digest(source)
        with target.open("xb") as destination:
            return digest(source, destination)


async def create(root: Path, url: str, bucket: str, client: Any, *, endpoint_url: str | None = None) -> None:
    """Create backup.

    Args:
        root (Path): Base directory for related files.
        url (str): Destination or resource address.
        bucket (str): Object storage bucket.
        client (Any): Client used to communicate with the underlying service.
        endpoint_url (str | None): Endpoint url.

    Returns:
        None.

    Raises:
        ValueError: Use a new, empty backup directory. Object length does not match its database record. Object checksum does not match its database record.
    """
    url = postgres_url(url)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or any(root.iterdir()):
        raise ValueError("Use a new, empty backup directory")
    (root / "objects").mkdir(mode=0o700)
    database = UtilityDependency(Utility.POSTGRES_DATABASE).resolve(url)
    repository = RepositoryDependency(Repository.BACKUP).resolve(database)
    try:
        async with repository.snapshot(bucket, endpoint_url) as (snapshot, created, history):
            with (root / "database.dump").open("xb") as archive:
                await _pg(
                    url,
                    "pg_dump",
                    "--no-password",
                    "--format=custom",
                    "--strict-names",
                    "--no-acl",
                    "--no-owner",
                    f"--snapshot={snapshot}",
                    *(f"--table=public.{name}" for name in TABLES),
                    *(f"--exclude-table-data=public.{name}" for name in SCHEMA_ONLY),
                    output=archive,
                )
            size, checksum = await asyncio.to_thread(file_digest, root / "database.dump")
            header = {
                "format": 2,
                "database": postgres_target(url).database,
                "bucket": bucket,
                "created_at": created.isoformat(),
                "migrations": [version for version, _ in history],
                "size": size,
                "sha256": checksum,
            }
            with (root / "manifest.jsonl").open("x", encoding="utf-8") as manifest:
                manifest.write(json.dumps(header) + "\n")
                async with repository.objects() as rows:
                    async for row in rows.mappings().yield_per(100):
                        key = row["key"]
                        actual, checksum = await asyncio.to_thread(
                            _download, client, bucket, key, object_path(root, key)
                        )
                        if actual != row["size"]:
                            raise ValueError("Object length does not match its database record")
                        if row["committed_sha256"] is not None and row["committed_sha256"] != checksum:
                            raise ValueError("Object checksum does not match its database record")
                        manifest.write(json.dumps({**row, "sha256": checksum}) + "\n")
    finally:
        await database.disconnect()
    # Written last. An interrupted snapshot cannot pass offline verification.
    with (root / "manifest.sha256").open("x", encoding="ascii") as marker:
        marker.write(file_digest(root / "manifest.jsonl")[1] + "\n")


def _entries(root: Path) -> Iterator[dict[str, Any]]:
    """Return entries.

    Args:
        root (Path): Base directory for related files.

    Returns:
        Iterator[dict[str, Any]]: Values yielded during entries.

    Raises:
        ValueError: Invalid manifest record.
    """
    with (root / "manifest.jsonl").open("rb") as manifest:
        while line := manifest.readline(65536):
            if not line.endswith(b"\n"):
                raise ValueError("Invalid manifest record")
            yield json.loads(line)


def verify(root: Path) -> dict[str, Any]:
    """Verify backup.

    Args:
        root (Path): Base directory for related files.

    Returns:
        dict[str, Any]: Header returned to the caller.

    Raises:
        ValueError: Incomplete or linked backup. Manifest checksum mismatch. Database archive mismatch. Missing committed checksum field. Object checksum differs from committed checksum. Object order or checksum mismatch.
    """
    marker = root / "manifest.sha256"
    if (
        root.is_symlink()
        or (root / "objects").is_symlink()
        or not (root / "objects").is_dir()
        or marker.is_symlink()
        or not marker.is_file()
    ):
        raise ValueError("Incomplete or linked backup")
    with marker.open("rb") as checksum:
        if checksum.read(66) != (file_digest(root / "manifest.jsonl")[1] + "\n").encode():
            raise ValueError("Manifest checksum mismatch")
    entries = _entries(root)
    header = next(entries, {})
    if header.get("format") not in (1, 2) or file_digest(root / "database.dump") != (
        header["size"],
        header["sha256"],
    ):
        raise ValueError("Database archive mismatch")
    previous = ""
    for item in entries:
        key = item["key"]
        if header["format"] == 2 and "committed_sha256" not in item:
            raise ValueError("Missing committed checksum field")
        if item.get("committed_sha256") is not None and item["committed_sha256"] != item["sha256"]:
            raise ValueError("Object checksum differs from committed checksum")
        if key <= previous or file_digest(object_path(root, key)) != (item["size"], item["sha256"]):
            raise ValueError("Object order or checksum mismatch")
        previous = key
    return header


def _require_empty_bucket(client: Any, bucket: str) -> None:
    """Require empty bucket.

    Args:
        client (Any): Client used to communicate with the underlying service.
        bucket (str): Object storage bucket.

    Returns:
        None.

    Raises:
        ValueError: Recovery bucket must be empty. Recovery bucket must have no previous versions. Recovery bucket has active multipart writes.
    """
    listing = client.list_objects_v2(Bucket=bucket, MaxKeys=1)
    if listing.get("KeyCount") != 0 or listing.get("Contents") or listing.get("IsTruncated"):
        raise ValueError("Recovery bucket must be empty")
    history = client.list_object_versions(Bucket=bucket, MaxKeys=1)
    if history.get("Versions") or history.get("DeleteMarkers") or history.get("IsTruncated") is not False:
        raise ValueError("Recovery bucket must have no previous versions")
    uploads = client.list_multipart_uploads(Bucket=bucket, MaxUploads=1)
    if uploads.get("Uploads") or uploads.get("IsTruncated") is not False:
        raise ValueError("Recovery bucket has active multipart writes")


def _recover_object(client: Any, bucket: str, root: Path, item: dict[str, Any]) -> None:
    """Recover object.

    Args:
        client (Any): Client used to communicate with the underlying service.
        bucket (str): Object storage bucket.
        root (Path): Base directory for related files.
        item (dict[str, Any]): Item.

    Returns:
        None.

    Raises:
        ValueError: Restored object checksum mismatch.
    """
    key = item["key"]
    with object_path(root, key).open("rb") as stream:
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=stream,
            ContentLength=item["size"],
            ContentType=item["content_type"],
            IfNoneMatch="*",
        )
    if _download(client, bucket, key) != (item["size"], item["sha256"]):
        raise ValueError("Restored object checksum mismatch")


async def _restore_database(archive: Path, url: str) -> None:
    # Older snapshots may carry reservations for uploads that later committed
    # on the source. Exclude deployment-local rows before any SQL is executed.
    """Restore database.

    Args:
        archive (Path): Archive.
        url (str): Destination or resource address.

    Returns:
        None.

    Raises:
        None.
    """
    name = postgres_target(url).database
    path = str(archive.resolve())
    with TemporaryFile() as listing, NamedTemporaryFile() as filtered:
        await _pg(url, "pg_restore", "--list", path, output=listing)
        listing.seek(0)
        for line in listing:
            if not re.search(rb"\bTABLE DATA\s+public\s+(?:upload_attempt|lattice_storage)(?:\s|$)", line):
                filtered.write(line)
        filtered.flush()
        await _pg(
            url,
            "pg_restore",
            "--no-password",
            "--no-owner",
            "--no-acl",
            "--exit-on-error",
            "--single-transaction",
            f"--use-list={filtered.name}",
            f"--dbname={name}",
            path,
        )


async def restore(root: Path, url: str, bucket: str, client: Any, *, endpoint_url: str | None = None) -> None:
    """Restore backup.

    Args:
        root (Path): Base directory for related files.
        url (str): Destination or resource address.
        bucket (str): Object storage bucket.
        client (Any): Client used to communicate with the underlying service.
        endpoint_url (str | None): Endpoint url.

    Returns:
        None.

    Raises:
        ValueError: Recovery requires a new database name and a new bucket name. Backup migrations differ from this release. Restore with the release that created it. Restored database differs from object manifest. Restored database lacks object records.
    """
    header = await asyncio.to_thread(verify, root)
    url = postgres_url(url)
    name = postgres_target(url).database
    storage_identity(bucket, endpoint_url)
    if name in {header["database"], "postgres", "template0", "template1"} or bucket == header["bucket"]:
        raise ValueError("Recovery requires a new database name and a new bucket name")
    recorded = header.get("migrations")
    if recorded is not None and recorded != list(checksums())[: len(recorded)]:
        raise ValueError(
            "Backup migrations differ from this release. Restore with the release that created it"
        )
    database = UtilityDependency(Utility.POSTGRES_DATABASE).resolve(url)
    repository = RepositoryDependency(Repository.BACKUP).resolve(database)
    try:
        await repository.require_empty()
        await asyncio.to_thread(_require_empty_bucket, client, bucket)
        entries = _entries(root)
        next(entries)
        for item in entries:
            await asyncio.to_thread(_recover_object, client, bucket, root, item)
        await _restore_database(root / "database.dump", url)
        await migrate(database)
        async with repository.restored(TABLES):
            entries = _entries(root)
            next(entries)
            async with repository.objects() as rows:
                async for row in rows.mappings().yield_per(100):
                    expected = next(entries, {})
                    if any(expected.get(k) != value for k, value in row.items()):
                        raise ValueError("Restored database differs from object manifest")
            if next(entries, None) is not None:
                raise ValueError("Restored database lacks object records")
            await bind_storage(database, bucket, endpoint_url)
    finally:
        await database.disconnect()


async def main() -> None:
    """Run the backup command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("action", choices=("create", "verify", "restore"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action == "verify":
        verify(args.directory)
    else:
        load_dotenv()
        prefix = "RECOVERY_" if args.action == "restore" else ""
        url, bucket = os.getenv(prefix + "DATABASE_URL"), os.getenv(prefix + "STORAGE_BUCKET")
        if not url or not bucket or not bucket.strip():
            parser.error(f"Set {prefix}DATABASE_URL and {prefix}STORAGE_BUCKET")
        url = postgres_url(url)
        storage = UtilityDependency(Utility.STORAGE_S3).resolve(bucket=bucket)
        try:
            operation = restore if prefix else create
            await operation(
                args.directory, url, bucket, storage._get_client(), endpoint_url=storage.endpoint_url
            )
        finally:
            await storage.close()
    print(f"{args.action} complete")


if __name__ == "__main__":
    asyncio.run(main())
