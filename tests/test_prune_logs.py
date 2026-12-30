"""Test prune logs behavior.

Run these cases with python -m pytest tests/test_prune_logs.py.

Class:
    None.

Method:
    test_prune_rejects_other_tables_and_empty_retention(table, days) (None): Verify that prune rejects other tables and empty retention.
    test_prune_removes_only_expired_rows_in_batches() (None): Verify that prune removes only expired rows in batches.

Var:
    None.

Example:
    None.
"""

import os
import pytest
from uuid import uuid4

from sqlalchemy import text

from migrations import migrate
from scripts.prune_logs import prune
from tests.test_backup import disposable_databases


@pytest.mark.asyncio
@pytest.mark.parametrize(("table", "days"), [("document", 30), ("transaction_log", 0)])
async def test_prune_rejects_other_tables_and_empty_retention(table, days):
    """Verify that prune rejects other tables and empty retention.

    Args:
        table (Any): Test fixture for table.
        days (Any): Test fixture for days.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError, match="at least one day"):
        await prune(None, table, days)


@pytest.mark.asyncio
@pytest.mark.skipif(not os.getenv("LATTICE_TEST_DATABASE_URL"), reason="No disposable PostgreSQL configured")
async def test_prune_removes_only_expired_rows_in_batches():
    """Verify that prune removes only expired rows in batches.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    async with disposable_databases(1) as (database,):
        await migrate(database)
        for age in (200, 120, 91, 89, 0):
            await database.execute(
                text("""
                INSERT INTO public.transaction_log (transaction_urn, created_at, method, route, status, elapsed_ms)
                VALUES (:id, now() - make_interval(days => :age), 'GET', 'unmatched', 200, 1)
            """).bindparams(id=uuid4(), age=age)
            )
        await database.execute(
            text("""
            INSERT INTO public.staff_access_log
                (transaction_urn, created_at, api_name, data_kind, record_urn, user_urn, ip_address)
            VALUES (:id, now() - interval '400 days', 'read', 'DOCUMENT_METADATA', :id, 'admin', '192.0.2.1')
        """).bindparams(id=uuid4())
        )
        assert await prune(database, "transaction_log", 90, batch=2) == 3
        assert await prune(database, "transaction_log", 90) == 0
        kept = await database.fetch_one(text("SELECT count(*) AS rows FROM public.transaction_log"))
        assert kept["rows"] == 2
        # The audit trail is only touched on request.
        assert await database.fetch_one(text("SELECT 1 FROM public.staff_access_log"))
        assert await prune(database, "staff_access_log", 365) == 1
