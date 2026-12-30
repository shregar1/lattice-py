"""Test database behavior.

Run these cases with python -m pytest tests/test_database.py.

Class:
    Line: Provide a line fixture for database tests.

Method:
    test_postgres_ddl_enforces_field_rules() (None): Verify that postgres ddl enforces field rules.
    test_document_migration_has_the_generated_constraints() (None): Verify that document migration has the generated constraints.
    test_lock_requires_a_service_transaction() (None): Verify that lock requires a service transaction.
    test_nested_transactions_reuse_only_the_calling_tasks_connection(monkeypatch) (None): Verify that nested transactions reuse only the calling tasks connection.
    test_postgres_engine_receives_positive_timeouts(monkeypatch) (None): Verify that postgres engine receives positive timeouts.

Var:
    None.

Example:
    None.
"""

import asyncio
import pytest
from contextlib import asynccontextmanager
from typing import Literal
from unittest.mock import Mock

from sqlalchemy.dialects.postgresql.asyncpg import dialect
from sqlalchemy.schema import CreateTable

from migrations import _scripts
from models.abstraction import IModel
from models.document import Document
from models.fields import ForeignKeyField, IntegerField, StringField
from repositories.upload import UploadRepository
from utilities.database.postgres import PostgresDatabaseUtility


class Line(IModel):
    """Provide a line fixture for database tests.

    Attributes:
        id (int): Id.
        document_id (int): Identifier for the document.
        units (int): Units.
        code (str): Machine-readable code.
        state (Literal['new', 'final']): Resources attached to the application instance.

    Methods:
        None.

    Example:
        None.
    """

    __tablename__ = "test_line"

    id: int
    document_id: int = ForeignKeyField(references="public.document.id")
    units: int = IntegerField(gt=0, lt=11, multiple_of=2)
    code: str = StringField(min_length=2, max_length=9)
    state: Literal["new", "final"]


def test_postgres_ddl_enforces_field_rules():
    """Verify that postgres ddl enforces field rules.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    sql = str(CreateTable(Line.__table__).compile(dialect=dialect()))
    assert "FOREIGN KEY(document_id) REFERENCES public.document (id)" in sql
    assert "CHECK (units > 0 AND units < 11)" in sql
    assert "CHECK (units % 2 = 0)" in sql
    assert "CHECK (char_length(code) >= 2)" in sql
    assert "VARCHAR(9)" in sql
    assert "state IN ('new', 'final')" in sql


def test_document_migration_has_the_generated_constraints():
    """Verify that document migration has the generated constraints.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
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
    """Verify that lock requires a service transaction.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    repo = UploadRepository(postgres_database=PostgresDatabaseUtility())
    with pytest.raises(RuntimeError, match="transaction"):
        await repo.lock(1)


@pytest.mark.asyncio
async def test_nested_transactions_reuse_only_the_calling_tasks_connection(monkeypatch):
    """Verify that nested transactions reuse only the calling tasks connection.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        ValueError: Cancel service operation.
    """
    engine = Mock()

    @asynccontextmanager
    async def begin():
        """Return begin.

        Args:
            None.

        Returns:
            Iterator: Values yielded during begin.

        Raises:
            None.
        """
        connection = Mock()
        connection.begin_nested.return_value = begin_savepoint()
        yield connection

    @asynccontextmanager
    async def begin_savepoint():
        """Return begin savepoint.

        Args:
            None.

        Returns:
            Iterator: Values yielded during begin savepoint.

        Raises:
            None.
        """
        yield

    engine.begin = begin
    monkeypatch.setattr("utilities.database.postgres._engine", lambda *_: engine)
    database = PostgresDatabaseUtility("postgresql://unused")

    async def child_task():
        """Return child task.

        Args:
            None.

        Returns:
            Any: Child returned to the caller.

        Raises:
            None.
        """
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
    """Verify that postgres engine receives positive timeouts.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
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
