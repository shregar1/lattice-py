import asyncio
from contextlib import asynccontextmanager
from typing import Literal
from unittest.mock import Mock

import pytest
from sqlalchemy.dialects.postgresql.asyncpg import dialect
from sqlalchemy.schema import CreateTable

from migrations import _scripts
from models.abstraction import IModel
from models.document import Document
from models.fields import ForeignKeyField, IntegerField, StringField
from repositories.upload import UploadRepository
from utilities.database.postgres import PostgresDatabaseUtility


class Line(IModel):
    __tablename__ = "test_line"

    id: int
    document_id: int = ForeignKeyField(references="public.document.id")
    units: int = IntegerField(gt=0, lt=11, multiple_of=2)
    code: str = StringField(min_length=2, max_length=9)
    state: Literal["new", "final"]


def test_postgres_ddl_enforces_field_rules():
    sql = str(CreateTable(Line.__table__).compile(dialect=dialect()))
    assert "FOREIGN KEY(document_id) REFERENCES public.document (id)" in sql
    assert "CHECK (units > 0 AND units < 11)" in sql
    assert "CHECK (units % 2 = 0)" in sql
    assert "CHECK (char_length(code) >= 2)" in sql
    assert "VARCHAR(9)" in sql
    assert "state IN ('new', 'final')" in sql


def test_document_migration_has_the_generated_constraints():
    sql = "\n".join(_scripts().values())
    for column in Document.__table__.c:
        assert column.name in sql
    for constraint in Document.__table__.constraints:
        if constraint.name:
            assert constraint.name in sql
    assert Document.__table__.c.urn.unique
    assert Document.__table__.c.storage_key.unique


@pytest.mark.asyncio
async def test_lock_requires_a_service_transaction():
    repo = UploadRepository(postgres_database=PostgresDatabaseUtility())
    with pytest.raises(RuntimeError, match="transaction"):
        await repo.lock(1)


@pytest.mark.asyncio
async def test_nested_transactions_reuse_only_the_calling_tasks_connection(monkeypatch):
    engine = Mock()

    @asynccontextmanager
    async def begin():
        connection = Mock()
        connection.begin_nested.return_value = begin_savepoint()
        yield connection

    @asynccontextmanager
    async def begin_savepoint():
        yield

    engine.begin = begin
    monkeypatch.setattr("utilities.database.postgres._engine", lambda *_: engine)
    database = PostgresDatabaseUtility("postgresql://unused")

    async def child_task():
        assert database.current_connection is None
        async with database.transaction() as child:
            return child

    with pytest.raises(ValueError):
        async with database.transaction() as outer:
            async with database.transaction() as nested:
                assert nested is outer
            outer.begin_nested.assert_called_once()
            assert await asyncio.create_task(child_task()) is not outer
            assert database.current_connection is outer
            raise ValueError("cancel service operation")
    assert database.current_connection is None


def test_postgres_engine_receives_positive_timeouts(monkeypatch):
    factory = Mock()
    monkeypatch.setattr("utilities.database.postgres.create_async_engine", factory)
    monkeypatch.setenv("POSTGRES_POOL_TIMEOUT_SECONDS", "7")
    monkeypatch.setenv("POSTGRES_CONNECT_TIMEOUT_SECONDS", "9")
    monkeypatch.setenv("POSTGRES_STATEMENT_TIMEOUT_MS", "8000")
    monkeypatch.setenv("POSTGRES_LOCK_TIMEOUT_MS", "1200")
    database = PostgresDatabaseUtility("postgresql://unused-timeouts")
    assert database.engine is factory.return_value
    options = factory.call_args.kwargs
    assert options["pool_timeout"] == 7
    assert options["connect_args"]["timeout"] == 9
    assert options["connect_args"]["server_settings"] == {"statement_timeout": "8000", "lock_timeout": "1200"}
    monkeypatch.setenv("POSTGRES_LOCK_TIMEOUT_MS", "0")
    with pytest.raises(ValueError, match="timeouts must be positive"):
        PostgresDatabaseUtility()
