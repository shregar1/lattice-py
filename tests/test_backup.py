"""Test backup behavior.

Run these cases with python -m pytest tests/test_backup.py.

Class:
    FakeS3: Provide a fake S3 fixture for backup tests.

Method:
    test_backup_covers_every_migrated_table() (None): Verify that backup covers every migrated table.
    disposable_databases(count) (Iterator): Return disposable databases.
    test_snapshot_must_match_the_migrated_schema(tmp_path, monkeypatch) (None): Verify that snapshot must match the migrated schema.
    legacy_manifest(tmp_path, name, key) (None): Process legacy manifest.
    archive(tmp_path) (Any): Return archive.
    test_offline_verification_rejects_corruption(archive, filename) (None): Verify that offline verification rejects corruption.
    test_offline_verification_compares_committed_checksum(archive) (None): Verify that offline verification compares committed checksum.
    test_restore_filters_deployment_data_but_preserves_schema(archive, monkeypatch) (None): Verify that restore filters deployment data but preserves schema.
    test_restore_rejects_source_identifiers_without_connecting(archive) (None): Verify that restore rejects source identifiers without connecting.
    test_invalid_postgres_target_fails_before_subprocess_or_writes(archive, url) (None): Verify that invalid postgres target fails before subprocess or writes.
    test_recovery_refuses_existing_objects_even_after_preflight(archive) (None): Verify that recovery refuses existing objects even after preflight.
    test_postgres_tools_receive_credentials_only_in_environment(monkeypatch, destination, host, port) (None): Verify that postgres tools receive credentials only in environment.
    legacy_snapshot(root, source, key, urn, monkeypatch) (None): Process legacy snapshot.
    insert_attempt(source) (None): Insert attempt.
    test_disposable_snapshot_roundtrip(tmp_path, legacy, monkeypatch) (None): Verify that disposable snapshot roundtrip.

Var:
    None.

Example:
    None.
"""

import hashlib
import io
import json
import migrations
import os
import pytest
import re
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import uuid4

from sqlalchemy import make_url, text

from migrations import migrate
from repositories.storage_binding import StorageMismatch, bind_storage, require_binding
from repositories.upload import UploadRepository
from scripts import backup
from scripts.reconcile_uploads import reconcile
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.database.target import postgres_url


class FakeS3:
    """Provide a fake S3 fixture for backup tests.

    Attributes:
        objects (dict): Objects.

    Methods:
        get_object(*, Bucket, Key) (dict): Get object.
        put_object(*, Bucket, Key, Body, ContentLength, ContentType, IfNoneMatch) (None): Process put object for FakeS3.
        list_objects_v2(*, Bucket, MaxKeys) (dict): List objects v2.
        list_object_versions(**kwargs) (dict): List object versions.
        list_multipart_uploads(**kwargs) (dict): List multipart uploads.

    Example:
        None.
    """

    def __init__(self):
        """Initialize FakeS3.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.objects = {}

    def get_object(self, *, Bucket, Key):
        """Get object.

        Args:
            Bucket (Any): Bucket.
            Key (Any): Key.

        Returns:
            dict: Object returned to the caller.

        Raises:
            None.
        """
        return {"Body": io.BytesIO(self.objects[Bucket, Key])}

    def put_object(self, *, Bucket, Key, Body, ContentLength, ContentType, IfNoneMatch):
        """Process put object for FakeS3.

        Args:
            Bucket (Any): Bucket.
            Key (Any): Key.
            Body (Any): Body.
            ContentLength (Any): Content length.
            ContentType (Any): Content type.
            IfNoneMatch (Any): If none match.

        Returns:
            None.

        Raises:
            FileExistsError: When (Bucket, Key) in self.objects evaluates to true.
        """
        assert IfNoneMatch == "*" and ContentType == "text/plain"
        if (Bucket, Key) in self.objects:
            raise FileExistsError(Key)
        data = Body.read()
        assert len(data) == ContentLength
        self.objects[Bucket, Key] = data

    def list_objects_v2(self, *, Bucket, MaxKeys):
        """List objects v2.

        Args:
            Bucket (Any): Bucket.
            MaxKeys (Any): Max keys.

        Returns:
            dict: List objects v2 result for FakeS3.

        Raises:
            None.
        """
        return {"KeyCount": int(any(bucket == Bucket for bucket, _ in self.objects))}

    def list_object_versions(self, **kwargs):
        """List object versions.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            dict: List object versions result for FakeS3.

        Raises:
            None.
        """
        return {"IsTruncated": False}

    def list_multipart_uploads(self, **kwargs):
        """List multipart uploads.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            dict: List multipart uploads result for FakeS3.

        Raises:
            None.
        """
        return {"IsTruncated": False}


def test_backup_covers_every_migrated_table():
    """Verify that backup covers every migrated table.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    created = set()
    for sql in migrations._scripts().values():
        created.update(re.findall(r"CREATE TABLE public\.(\w+)", sql))
    assert created and created | {"lattice_migrations", "document_id_seq"} == set(backup.TABLES)


@asynccontextmanager
async def disposable_databases(count):
    """Return disposable databases.

    Args:
        count (int): Count.

    Returns:
        Iterator: Values yielded during disposable databases.

    Raises:
        None.
    """
    admin_url = postgres_url(os.environ["LATTICE_TEST_DATABASE_URL"])
    admin = PostgresDatabaseUtility(admin_url)
    created, databases = [], []
    try:
        async with admin.engine.connect() as connection:
            await connection.execution_options(isolation_level="AUTOCOMMIT")
            for _ in range(count):
                name = "lattice_restore_test_" + uuid4().hex
                await connection.exec_driver_sql(f'CREATE DATABASE "{name}" TEMPLATE template0')
                created.append(name)
                url = make_url(admin_url).set(database=name).render_as_string(hide_password=False)
                databases.append(PostgresDatabaseUtility(url, pool_size=2))
        yield databases
    finally:
        for database in databases:
            await database.disconnect()
        try:
            async with admin.engine.connect() as connection:
                await connection.execution_options(isolation_level="AUTOCOMMIT")
                for name in created:
                    await connection.exec_driver_sql(f'DROP DATABASE "{name}"')
        finally:
            await admin.disconnect()


@pytest.mark.asyncio
@pytest.mark.skipif(not os.getenv("LATTICE_TEST_DATABASE_URL"), reason="No disposable PostgreSQL configured")
async def test_snapshot_must_match_the_migrated_schema(tmp_path, monkeypatch):
    """Verify that snapshot must match the migrated schema.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    client = FakeS3()
    async with disposable_databases(2) as (source, target):
        await migrate(source)
        await bind_storage(source, "source")
        # A rolled-back release still runs its daily backup against the newer schema.
        older = dict(list(migrations._scripts().items())[:-1])
        with monkeypatch.context() as patch:
            patch.setattr(migrations, "_scripts", lambda: older)
            with pytest.raises(ValueError, match="migrations differ"):
                await backup.create(tmp_path / "older-tool", source.url, "source", client)
        assert not (tmp_path / "older-tool" / "manifest.sha256").exists()

        # An archive from a tool without that guard records 0004 but omits its tables.
        root = tmp_path / "partial"
        with monkeypatch.context() as patch:
            patch.setattr(backup, "TABLES", tuple(t for t in backup.TABLES if not t.endswith("_log")))
            await backup.create(root, source.url, "source", client)
        assert backup.verify(root)["migrations"] == list(migrations._scripts())
        with pytest.raises(ValueError, match="omits tables"):
            await backup.restore(root, target.url, "target", client)
        assert not await target.fetch_one(text("SELECT 1 FROM public.lattice_storage"))

        newer = tmp_path / "newer"
        await backup.create(newer, source.url, "source", client)
        with monkeypatch.context() as patch:
            patch.setattr(migrations, "_scripts", lambda: older)
            with pytest.raises(ValueError, match="migrations differ"):
                await backup.restore(newer, target.url, "other", FakeS3())


def legacy_manifest(tmp_path, name, key):
    """Process legacy manifest.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        name (Any): Name that identifies the requested item.
        key (Any): Lookup key for the requested entry.

    Returns:
        None.

    Raises:
        None.
    """
    (tmp_path / "objects").mkdir()
    backup.object_path(tmp_path, key).write_bytes(b"hello")
    length, checksum = backup.file_digest(tmp_path / "database.dump")
    header = {
        "format": 1,
        "database": name,
        "bucket": "source",
        "size": length,
        "sha256": checksum,
    }
    item = {
        "key": key,
        "size": 5,
        "sha256": hashlib.sha256(b"hello").hexdigest(),
        "content_type": "text/plain",
    }
    manifest = (json.dumps(header) + "\n" + json.dumps(item) + "\n").encode()
    (tmp_path / "manifest.jsonl").write_bytes(manifest)
    (tmp_path / "manifest.sha256").write_text(hashlib.sha256(manifest).hexdigest() + "\n")


@pytest.fixture
def archive(tmp_path):
    """Return archive.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        Any: Tmp path returned to the caller.

    Raises:
        None.
    """
    (tmp_path / "database.dump").write_bytes(b"dump")
    legacy_manifest(tmp_path, "original", "key")
    return tmp_path


@pytest.mark.parametrize("filename", ["manifest.jsonl", "database.dump", "object"])
def test_offline_verification_rejects_corruption(archive, filename):
    """Verify that offline verification rejects corruption.

    Args:
        archive (Any): Test fixture for archive.
        filename (str): Name of the file being processed.

    Returns:
        None.

    Raises:
        None.
    """
    assert backup.verify(archive)["database"] == "original"
    path = backup.object_path(archive, "key") if filename == "object" else archive / filename
    path.write_bytes(b"broken")
    with pytest.raises(ValueError):
        backup.verify(archive)


def test_offline_verification_compares_committed_checksum(archive):
    """Verify that offline verification compares committed checksum.

    Args:
        archive (Any): Test fixture for archive.

    Returns:
        None.

    Raises:
        None.
    """
    header, item = backup._entries(archive)
    header["format"] = 2
    item["committed_sha256"] = hashlib.sha256(b"world").hexdigest()
    manifest = (json.dumps(header) + "\n" + json.dumps(item) + "\n").encode()
    (archive / "manifest.jsonl").write_bytes(manifest)
    (archive / "manifest.sha256").write_text(hashlib.sha256(manifest).hexdigest() + "\n")
    with pytest.raises(ValueError, match="committed checksum"):
        backup.verify(archive)


@pytest.mark.asyncio
async def test_restore_filters_deployment_data_but_preserves_schema(archive, monkeypatch):
    """Verify that restore filters deployment data but preserves schema.

    Args:
        archive (Any): Test fixture for archive.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    keep = (
        b"; Archive\n"
        b"1; 1259 22 TABLE public upload_attempt worker\n"
        b"2; 1259 23 TABLE public lattice_storage worker\n"
        b"3; 0 21 TABLE DATA public document worker\n"
        b"4; 0 24 TABLE DATA public lattice_migrations worker\n"
        b"5; 0 25 SEQUENCE SET public document_id_seq worker\n"
    )
    calls = []

    async def pg(url, *args, output=None):
        """Process pg.

        Args:
            url (str): Destination or resource address.
            args (tuple): Additional positional arguments.
            output (Any): Output.

        Returns:
            None.

        Raises:
            None.
        """
        calls.append(args)
        if "--list" in args:
            output.write(keep)
            output.write(b"6; 0 22 TABLE DATA public upload_attempt worker\n")
            output.write(b"7; 0 23 TABLE DATA public lattice_storage worker\n")
        else:
            path = next(arg.removeprefix("--use-list=") for arg in args if arg.startswith("--use-list="))
            assert Path(path).read_bytes() == keep
            assert "--single-transaction" in args and "--dbname=new_db" in args

    monkeypatch.setattr(backup, "_pg", pg)
    await backup._restore_database(archive / "database.dump", "postgresql://unused/new_db")
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_restore_rejects_source_identifiers_without_connecting(archive):
    """Verify that restore rejects source identifiers without connecting.

    Args:
        archive (Any): Test fixture for archive.

    Returns:
        None.

    Raises:
        None.
    """
    for database, bucket in (("original", "new"), ("recovery", "source"), ("postgres", "new")):
        with pytest.raises(ValueError, match="new database"):
            await backup.restore(archive, f"postgresql://unused/{database}", bucket, FakeS3())


@pytest.mark.asyncio
@pytest.mark.parametrize("url", ["postgresql:///implicit", "postgresql://one/db?host=two"])
async def test_invalid_postgres_target_fails_before_subprocess_or_writes(archive, url):
    """Verify that invalid postgres target fails before subprocess or writes.

    Args:
        archive (Any): Test fixture for archive.
        url (str): Destination or resource address.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError, match="explicit PostgreSQL"):
        await backup._pg(url, "pg_dump")
    with pytest.raises(ValueError, match="explicit PostgreSQL"):
        await backup.create(archive / "new", url, "source", FakeS3())
    assert not (archive / "new").exists()
    with pytest.raises(ValueError, match="explicit PostgreSQL"):
        await backup.restore(archive, url, "target", FakeS3())


def test_recovery_refuses_existing_objects_even_after_preflight(archive):
    """Verify that recovery refuses existing objects even after preflight.

    Args:
        archive (Any): Test fixture for archive.

    Returns:
        None.

    Raises:
        None.
    """
    client = FakeS3()
    backup._require_empty_bucket(client, "target")
    client.objects["target", "key"] = b"existing"
    with pytest.raises(ValueError, match="empty"):
        backup._require_empty_bucket(client, "target")
    item = list(backup._entries(archive))[1]
    with pytest.raises(FileExistsError):
        backup._recover_object(client, "target", archive, item)
    assert client.objects["target", "key"] == b"existing"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("destination", "host", "port"),
    [
        ("/database?host=/tmp/socket&port=5555", "/tmp/socket", "5555"),
        ("db.example.org/database", "db.example.org", "5432"),
    ],
)
async def test_postgres_tools_receive_credentials_only_in_environment(monkeypatch, destination, host, port):
    """Verify that postgres tools receive credentials only in environment.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        destination (Any): Test fixture for destination.
        host (str): Test fixture for host.
        port (int): Test fixture for port.

    Returns:
        None.

    Raises:
        None.
    """

    class Finished:
        """Provide a finished fixture for backup tests.

        Attributes:
            returncode (int): Returncode.

        Methods:
            wait() (Any): Wait finished.

        Example:
            None.
        """

        returncode = 0

        async def wait(self):
            """Wait finished.

            Args:
                None.

            Returns:
                Any: Returncode returned to the caller.

            Raises:
                None.
            """
            return self.returncode

    async def capture(*args, env, stdout):
        """Capture test backup.

        Args:
            args (tuple): Additional positional arguments.
            env (Any): Env.
            stdout (Any): Stdout.

        Returns:
            Finished: Capture result.

        Raises:
            None.
        """
        assert "password-test" not in repr(args)
        assert env["PGPASSWORD"] == "password-test"
        assert env["PGHOST"] == host and env["PGPORT"] == port
        assert env["PGDATABASE"] == "database"
        assert "PGHOSTADDR" not in env
        assert "UNRELATED_SECRET" not in env
        return Finished()

    monkeypatch.setenv("UNRELATED_SECRET", "hidden")
    monkeypatch.setenv("PGHOSTADDR", "192.0.2.1")
    monkeypatch.setenv("PGPORT", "8888")
    monkeypatch.setattr(backup.asyncio, "create_subprocess_exec", capture)
    await backup._pg("postgresql://user:password-test@" + destination, "pg_dump")


async def legacy_snapshot(root, source, key, urn, monkeypatch):
    # Reproduce a genuine pre-integrity dump, including live reservation data.
    """Process legacy snapshot.

    Args:
        root (Path): Base directory for related files.
        source (str): Source snapshot or input from which records are derived.
        key (Any): Lookup key for the requested entry.
        urn (str): Stable resource or transaction identifier.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    old = {name: sql for name, sql in migrations._scripts().items() if name.startswith(("0001_", "0002_"))}
    with monkeypatch.context() as patch:
        patch.setattr(migrations, "_scripts", lambda: old)
        await migrate(source)
    await source.execute(
        text("""
        INSERT INTO public.document (urn, owner, storage_key, file_name, content_type, size_bytes, created_at)
        VALUES (:urn, 'owner', :key, 'hello.txt', 'text/plain', 5, now())
    """).bindparams(urn=urn, key=key)
    )
    await insert_attempt(source)
    with (root / "database.dump").open("xb") as archive:
        await backup._pg(
            source.url,
            "pg_dump",
            "--no-password",
            "--format=custom",
            "--no-acl",
            "--no-owner",
            "--table=public.document",
            "--table=public.document_id_seq",
            "--table=public.upload_attempt",
            "--table=public.lattice_migrations",
            output=archive,
        )
    legacy_manifest(root, make_url(source.url).database, key)


async def insert_attempt(source):
    """Insert attempt.

    Args:
        source (str): Source snapshot or input from which records are derived.

    Returns:
        None.

    Raises:
        None.
    """
    await source.execute(
        text("""
        INSERT INTO public.upload_attempt (storage_key, urn, bucket, created_at)
        VALUES (:key, :urn, 'source', now() - interval '3 days')
    """).bindparams(key=str(uuid4()), urn=uuid4())
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("legacy", [False, True])
@pytest.mark.skipif(not os.getenv("LATTICE_TEST_DATABASE_URL"), reason="No disposable PostgreSQL configured")
async def test_disposable_snapshot_roundtrip(tmp_path, legacy, monkeypatch):
    """Verify that disposable snapshot roundtrip.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        legacy (Any): Test fixture for legacy.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    admin_url = postgres_url(os.environ["LATTICE_TEST_DATABASE_URL"])
    admin = PostgresDatabaseUtility(admin_url)
    created = []
    databases = []
    client = FakeS3()
    try:
        async with admin.engine.connect() as connection:
            await connection.execution_options(isolation_level="AUTOCOMMIT")
            for _ in range(2):
                name = "lattice_restore_test_" + uuid4().hex
                await connection.exec_driver_sql(f'CREATE DATABASE "{name}" TEMPLATE template0')
                created.append(name)
                url = make_url(admin_url).set(database=name).render_as_string(hide_password=False)
                # Application and backup jobs run in separate processes and pools.
                databases.append(PostgresDatabaseUtility(url, pool_size=2))
        source, target = databases
        key, urn = str(uuid4()), uuid4()
        root = tmp_path / "snapshot"
        root.mkdir()
        checksum = hashlib.sha256(b"hello").hexdigest()
        if legacy:
            await legacy_snapshot(root, source, key, urn, monkeypatch)
        else:
            await migrate(source)
            await bind_storage(source, "source")
            await insert_attempt(source)
            repo = UploadRepository(postgres_database=source)
            await repo.record(
                urn=urn,
                owner="owner",
                storage_key=key,
                file_name="hello.txt",
                content_type="text/plain",
                size_bytes=5,
                created_at=datetime.now(UTC),
                sha256=checksum,
            )
            await source.execute(
                text("""
                INSERT INTO public.staff_access_log
                    (transaction_urn, api_name, data_kind, record_urn, user_urn, ip_address)
                VALUES (:id, 'read', 'DOCUMENT_METADATA', :urn, 'admin', '192.0.2.1')
            """).bindparams(id=uuid4(), urn=urn)
            )
            with pytest.raises(StorageMismatch):
                await backup.create(tmp_path / "mismatch", source.url, "other", client)
            client.objects["source", key] = b"wrong"
            with pytest.raises(ValueError, match="checksum"):
                await backup.create(tmp_path / "corrupt", source.url, "source", client)
            assert not (tmp_path / "corrupt" / "manifest.sha256").exists()
            client.objects["source", key] = b"hello"
            later_key, later_urn = str(uuid4()), uuid4()
            async with repo.attempt(later_urn, later_key, "source"):
                client.objects["source", later_key] = b"later"
                await backup.create(root, source.url, "source", client)
                await repo.record(
                    urn=later_urn,
                    owner="owner",
                    storage_key=later_key,
                    file_name="later.txt",
                    content_type="text/plain",
                    size_bytes=5,
                    created_at=datetime.now(UTC),
                    sha256=hashlib.sha256(b"later").hexdigest(),
                )
            assert len(await source.fetch(text("SELECT urn FROM public.document"))) == 2
        assert backup.verify(root)["format"] == (1 if legacy else 2)
        with (tmp_path / "toc").open("w+b") as toc:
            await backup._pg(source.url, "pg_restore", "--list", str(root / "database.dump"), output=toc)
            toc.seek(0)
            listing = toc.read()
            assert (b"TABLE DATA public upload_attempt " in listing) == legacy
            assert b"TABLE DATA public lattice_storage " not in listing
        endpoint = "https://recovery.example.org"
        await backup.restore(root, target.url, "target", client, endpoint_url=endpoint)
        await require_binding(target, "target", endpoint)
        wrong_store = AsyncMock(bucket="source", endpoint_url=None)
        with pytest.raises(StorageMismatch):
            await reconcile(UploadRepository(postgres_database=target), wrong_store, apply=True)
        wrong_store.ready.assert_not_awaited()
        wrong_store.delete_object.assert_not_awaited()
        if not legacy:
            assert client.objects["source", later_key] == b"later"
            assert ("target", later_key) not in client.objects
        assert not await target.fetch_one(text("SELECT 1 FROM public.upload_attempt"))
        assert await source.fetch_one(text("SELECT 1 FROM public.upload_attempt"))
        [row] = await target.fetch(text("SELECT urn, storage_key, owner, sha256 FROM public.document"))
        assert row["urn"] == urn and row["owner"] == "owner"
        assert row["sha256"] == (None if legacy else checksum)
        assert client.objects["target", row["storage_key"]] == b"hello"
        assert await migrate(target) == []
        audits = await target.fetch(text("SELECT record_urn FROM public.staff_access_log"))
        assert [row["record_urn"] for row in audits] == ([] if legacy else [urn])
        with pytest.raises(ValueError, match="database must be empty"):
            await backup.restore(root, target.url, "other-target", client)
    finally:
        for database in databases:
            await database.disconnect()
        try:
            async with admin.engine.connect() as connection:
                await connection.execution_options(isolation_level="AUTOCOMMIT")
                for name in created:
                    await connection.exec_driver_sql(f'DROP DATABASE "{name}"')
        finally:
            await admin.disconnect()
