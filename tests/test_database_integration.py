"""Set LATTICE_TEST_DATABASE_URL to a disposable PostgreSQL database. Never uses DATABASE_URL.

Run these cases with python -m pytest tests/test_database_integration.py.

Class:
    None.

Method:
    database() (Iterator): Return database.
    sample() (dict): Sample test database integration.
    test_migration_readiness_and_schema(database, monkeypatch) (None): Verify that migration readiness and schema.
    test_row_lock_and_multiple_writes_roll_back_together(database) (None): Verify that row lock and multiple writes roll back together.
    test_database_rejects_invalid_raw_sql_and_savepoint_recovers(database) (None): Verify that database rejects invalid raw sql and savepoint recovers.
    test_generated_constraints_and_document_ownership(database) (None): Verify that generated constraints and document ownership.
    test_readiness_requires_writable_connection_and_id_sequence(database) (None): Verify that readiness requires writable connection and id sequence.
    test_tenant_is_part_of_document_ownership_even_when_null(database) (None): Verify that tenant is part of document ownership even when null.
    test_crash_recovery_protects_recent_and_locked_attempts(database) (None): Verify that crash recovery protects recent and locked attempts.
    test_reader_role_cannot_pass_readiness(database) (None): Verify that reader role cannot pass readiness.

Var:
    URL (Any): Named value for url.
    pytestmark (list): Pytestmark.

Example:
    None.
"""

import asyncio
import migrations
import os
import pytest
import pytest_asyncio
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import delete, select, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from exceptions.app import ForbiddenException
from models.document import Document
from repositories.upload import UploadRepository
from tests.test_database import Line
from utilities.request.context import clear_request_context, set_request_context

URL = os.environ.get("LATTICE_TEST_DATABASE_URL")
pytestmark = [pytest.mark.asyncio, pytest.mark.skipif(not URL, reason="No disposable PostgreSQL configured")]


@pytest_asyncio.fixture
async def database():
    """Return database.

    Args:
        None.

    Returns:
        Iterator: Values yielded during database.

    Raises:
        None.
    """
    assert URL
    db = UtilityDependency(Utility.POSTGRES_DATABASE).resolve(url=URL)
    try:
        yield db
    finally:
        clear_request_context()
        await db.disconnect()


def sample():
    """Sample test database integration.

    Args:
        None.

    Returns:
        dict: Sample result.

    Raises:
        None.
    """
    urn = uuid4()
    return {
        "urn": urn,
        "owner": "sample",
        "storage_key": f"test/{urn}",
        "file_name": "first.txt",
        "content_type": "text/plain",
        "size_bytes": 27,
        "created_at": datetime.now(UTC),
    }


async def test_migration_readiness_and_schema(database, monkeypatch):
    """Verify that migration readiness and schema.

    Args:
        database (Any): Database used by this operation.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    repo = UploadRepository(postgres_database=database)
    async with database.transaction() as connection:
        exists = await connection.exec_driver_sql("SELECT to_regclass('public.upload_attempt') IS NOT NULL")
        assert await repo.ready() == exists.scalar_one()
        await migrations.migrate(database)
        assert await migrations.migrate(database) == []
        assert await repo.ready()
        scripts = migrations._scripts()
        scripts["0001_document.sql"] += "\n-- changed after deployment"
        monkeypatch.setattr(migrations, "_scripts", lambda: scripts)
        with pytest.raises(RuntimeError, match="history differs"):
            await migrations.migrate(database)


async def test_row_lock_and_multiple_writes_roll_back_together(database):
    """Verify that row lock and multiple writes roll back together.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        RuntimeError: Cancel service.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    set_request_context(user_urn="sample")
    original, extra = sample(), sample()
    table = Document.__table__
    document = await repo.record(**original)
    query = select(table.c.id).where(table.c.id == document.id).with_for_update(nowait=True)
    try:
        with pytest.raises(RuntimeError, match="cancel service"):
            async with database.transaction():
                assert await repo.lock(document.id) == document
                # A different task must neither join the transaction nor be able to take the lock.
                with pytest.raises(DBAPIError) as error:
                    await asyncio.create_task(database.fetch_one(query))
                assert error.value.orig.sqlstate == "55P03"
                await repo.patch(document.id, {"file_name": "changed.txt"})
                await repo.record(**extra)
                assert (await repo.find_by_id(document.id)).file_name == "changed.txt"
                raise RuntimeError("cancel service")
        assert await database.fetch_one(query)
        assert await repo.find_by_id(document.id) == document
        assert await repo.find_by_urn(str(extra["urn"])) is None
    finally:
        await database.execute(delete(table).where(table.c.urn.in_([original["urn"], extra["urn"]])))


async def test_database_rejects_invalid_raw_sql_and_savepoint_recovers(database):
    """Verify that database rejects invalid raw sql and savepoint recovers.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        None.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    values = sample()
    table = Document.__table__
    document = await repo.record(**values)
    try:
        async with database.transaction():
            with pytest.raises(IntegrityError) as error:
                await repo.record(**values)
            assert error.value.orig.sqlstate == "23505"
            with pytest.raises(IntegrityError) as error:
                async with database.transaction() as connection:
                    await connection.exec_driver_sql(
                        "UPDATE public.document SET size_bytes = 0 WHERE id = $1", (document.id,)
                    )
            assert error.value.orig.sqlstate == "23514"
            assert await repo.find_by_urn(str(document.urn)) == document
    finally:
        await database.execute(delete(table).where(table.c.id == document.id))


async def test_generated_constraints_and_document_ownership(database):
    """Verify that generated constraints and document ownership.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        None.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    async with database.transaction() as connection:
        # Roll back all the test DDL and sample rows before leaving this transaction.
        await connection.run_sync(Line.__table__.create)
        document = await repo.record(**sample())
        set_request_context(user_urn="other")
        assert await repo.find_by_id(document.id) is None
        with pytest.raises(ForbiddenException):
            await repo.record(**sample())
        for parent, units, code, state, sqlstate in [
            (-1, 2, "ok", "new", "23503"),
            (document.id, 0, "ok", "new", "23514"),
            (document.id, 3, "ok", "new", "23514"),
            (document.id, 2, "x", "new", "23514"),
            (document.id, 2, "ok", "unknown", "23514"),
        ]:
            with pytest.raises(IntegrityError) as error:
                async with database.transaction():
                    await connection.exec_driver_sql(
                        "INSERT INTO public.test_line(document_id, units, code, state) VALUES ($1, $2, $3, $4)",
                        (parent, units, code, state),
                    )
            assert error.value.orig.sqlstate == sqlstate
        await connection.rollback()


async def test_readiness_requires_writable_connection_and_id_sequence(database):
    """Verify that readiness requires writable connection and id sequence.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        None.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    assert await repo.ready()
    async with database.transaction() as connection:
        await connection.exec_driver_sql("SET TRANSACTION READ ONLY")
        assert not await repo.ready()
    async with database.transaction() as connection:
        await connection.exec_driver_sql("ALTER SEQUENCE public.document_id_seq OWNED BY NONE")
        assert not await repo.ready()
        await connection.rollback()
    assert await repo.ready()


async def test_tenant_is_part_of_document_ownership_even_when_null(database):
    """Verify that tenant is part of document ownership even when null.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        None.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    async with database.transaction() as connection:
        set_request_context(user_urn="sample", tenant_urn="a")
        scoped = await repo.record(**sample())
        assert scoped.tenant_urn == "a"
        assert await repo.find_by_urn(str(scoped.urn)) == scoped
        set_request_context(tenant_urn=None)
        unscoped = await repo.record(**sample())
        assert await repo.find_by_id(unscoped.id) == unscoped
        assert await repo.find_by_urn(str(scoped.urn)) is None
        set_request_context(tenant_urn="b")
        assert await repo.find_by_id(scoped.id) is None
        assert await repo.find_by_id(unscoped.id) is None
        await connection.rollback()


async def test_crash_recovery_protects_recent_and_locked_attempts(database):
    """Verify that crash recovery protects recent and locked attempts.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        RuntimeError: Crash before commit.
        OSError: Storage down.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    key, urn, bucket = str(uuid4()), uuid4(), str(uuid4())

    async def claim():
        """Claim test database integration.

        Args:
            None.

        Returns:
            Any: Claimed returned to the caller.

        Raises:
            None.
        """
        async with repo.claim_cleanup(bucket, key) as claimed:
            return claimed

    try:
        with pytest.raises(RuntimeError, match="crash"):
            async with repo.attempt(urn, key, bucket):
                await repo.record(**{**sample(), "storage_key": key, "urn": urn})
                raise RuntimeError("crash before commit")
        assert await repo.find_by_urn(str(urn)) is None
        assert not await claim()
        await database.execute(
            text(
                "UPDATE public.upload_attempt SET created_at = now() - interval '25 hours' WHERE storage_key = :key"
            ).bindparams(key=key)
        )
        assert [k async for k in repo.stale_keys(bucket)] == [key]
        assert [k async for k in repo.stale_keys("other-" + bucket)] == []
        async with database.transaction() as connection:
            await connection.execute(
                text("DELETE FROM public.upload_attempt WHERE storage_key = :key"), {"key": key}
            )
            assert not await asyncio.create_task(claim())
            await connection.rollback()
        with pytest.raises(OSError, match="storage down"):
            async with repo.claim_cleanup(bucket, key) as claimed:
                assert claimed
                raise OSError("storage down")
        assert await claim()
        assert not await claim()
    finally:
        await repo.forget_attempt(key)
        await database.execute(delete(Document.__table__).where(Document.__table__.c.urn == urn))


async def test_reader_role_cannot_pass_readiness(database):
    """Verify that reader role cannot pass readiness.

    Args:
        database (Any): Database used by this operation.

    Returns:
        None.

    Raises:
        None.
    """
    await migrations.migrate(database)
    repo = UploadRepository(postgres_database=database)
    # Roll back both the generated role and its grants.
    reader = "lattice_reader_" + uuid4().hex
    async with database.transaction() as conn:
        await conn.exec_driver_sql(f"CREATE ROLE {reader} NOLOGIN")
        await conn.exec_driver_sql(f"GRANT SELECT ON public.document, public.upload_attempt TO {reader}")
        await conn.exec_driver_sql(f"SET LOCAL ROLE {reader}")
        assert not await repo.ready()
        await conn.rollback()
    assert await repo.ready()
