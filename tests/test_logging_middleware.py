"""Test logging middleware behavior.

Run these cases with python -m pytest tests/test_logging_middleware.py.

Class:
    None.

Method:
    document(tmp_path) (Iterator): Return document.
    test_transaction_and_staff_events(document, tmp_path) (None): Verify that transaction and staff events.
    test_audit_failure_withholds_private_response(document, tmp_path) (None): Verify that audit failure withholds private response.
    test_local_shutdown_flushes_transactions(tmp_path) (None): Verify that local shutdown flushes transactions.
    test_postgres_middleware_persistence(tmp_path) (None): Verify that postgres middleware persistence.
    test_transaction_writer_continues_after_failure() (None): Verify that transaction writer continues after failure.
    test_lost_transaction_summaries_are_counted() (None): Verify that lost transaction summaries are counted.

Var:
    None.

Example:
    None.
"""

import httpx
import os
import pytest
import sqlite3
from contextlib import closing
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app import Application
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.layer.middleware import Middleware
from factories.middleware import MiddlewareFactory
from middlewares import StaffAccessLogMiddleware, TransactionLogMiddleware
from migrations import migrate
from services.transaction_log import TransactionLogWriter
from startup import logger
from utilities import metrics
from utilities.hmac import DeviceHMAC


@pytest.fixture
def document(tmp_path):
    """Return document.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        Iterator: Values yielded during document.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path, document_read=True))
    urn = str(uuid4())
    token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN", tenant_urn="tenant")
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        yield client, urn, {"authorization": f"Bearer {token}"}


def test_transaction_and_staff_events(document, tmp_path):
    """Verify that transaction and staff events.

    Args:
        document (Any): Test fixture for document.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    registry = MiddlewareFactory().registry()
    assert registry[Middleware.STAFF_ACCESS_LOG] is StaffAccessLogMiddleware
    assert registry[Middleware.TRANSACTION_LOG] is TransactionLogMiddleware
    client, urn, headers = document
    messages = []
    sink = logger.add(lambda message: messages.append(message.record["message"]))
    try:
        url = DOCUMENT_METADATA.url.format(urn=urn)
        denied = client.get(url)
        missing = client.get(url, headers=headers)
        upload = client.post(
            APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
            headers=headers,
            files={"file": ("confidential.txt", b"private contents")},
        )
        read = client.get(url + "?secret=private-query", headers=headers)
    finally:
        logger.remove(sink)

    responses = [denied, missing, upload, read]
    assert [r.status_code for r in responses] == [401, 404, 201, 200]
    transactions = [m for m in messages if m.startswith("transaction ")]
    assert len(transactions) == len(responses)
    for response, event in zip(responses, transactions, strict=True):
        assert response.headers["x-transaction-urn"] in event
        assert f"status={response.status_code}" in event
        assert urn not in event
    assert DOCUMENT_METADATA.url in transactions[-1]
    with closing(sqlite3.connect(tmp_path / "middleware.sqlite3")) as connection:
        connection.row_factory = sqlite3.Row
        audits = [dict(row) for row in connection.execute("SELECT * FROM staff_access_log")]
    assert audits[0].pop("created_at")
    assert audits == [
        {
            "transaction_urn": read.headers["x-transaction-urn"],
            "api_name": DOCUMENT_METADATA.operation_id,
            "data_kind": "DOCUMENT_METADATA",
            "record_urn": urn,
            "user_urn": "owner",
            "tenant_urn": "tenant",
            "ip_address": "unknown",
        }
    ]
    for value in (
        headers["authorization"].split()[1],
        "confidential.txt",
        "private contents",
        "private-query",
    ):
        assert value not in "".join(messages) + str(audits)


def test_audit_failure_withholds_private_response(document, tmp_path):
    """Verify that audit failure withholds private response.

    Args:
        document (Any): Test fixture for document.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    client, urn, headers = document
    upload = client.post(
        APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
        headers=headers,
        files={"file": ("confidential.txt", b"private contents")},
    )
    assert upload.status_code == 201

    with closing(sqlite3.connect(tmp_path / "middleware.sqlite3")) as connection:
        connection.execute("DROP TABLE staff_access_log")
    assert client.get("/ready").status_code == 503
    failures = metrics._COUNTERS["staff_access_log_failures"]
    response = client.get(DOCUMENT_METADATA.url.format(urn=urn), headers=headers)
    assert response.status_code == 500
    assert metrics._COUNTERS["staff_access_log_failures"] == failures + 1
    assert "confidential.txt" not in response.text
    assert "staff_access_log" not in response.text
    assert response.headers["x-transaction-urn"] == response.json()["transactionUrn"]


def test_local_shutdown_flushes_transactions(tmp_path):
    """Verify that local shutdown flushes transactions.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path, metrics_token="m" * 40))
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        # Probes and scrapes are counted by metrics and kept out of the table.
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 200
        assert client.get("/metrics", headers={"authorization": "Bearer " + "m" * 40}).status_code == 200
        first = client.get("/secret-document?private=value")
        denied = client.get("/secret-document")
    with closing(sqlite3.connect(tmp_path / "middleware.sqlite3")) as connection:
        rows = connection.execute(
            "SELECT transaction_urn, method, route, status, elapsed_ms, user_urn FROM transaction_log ORDER BY rowid"
        ).fetchall()
    assert len(rows) == 2
    for row, response, template in zip(rows, [first, denied], ["unmatched", "unmatched"], strict=True):
        assert row[:4] == (response.headers["x-transaction-urn"], "GET", template, response.status_code)
        assert row[4] >= 0 and row[5] is None


@pytest.mark.asyncio
@pytest.mark.skipif(not os.getenv("LATTICE_TEST_DATABASE_URL"), reason="No disposable PostgreSQL configured")
async def test_postgres_middleware_persistence(tmp_path):
    """Verify that postgres middleware persistence.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    from repositories.local_upload import LocalDocuments

    app = Application(
        Settings(
            local_directory=tmp_path, document_read=True, database_url=os.environ["LATTICE_TEST_DATABASE_URL"]
        ),
        records=LocalDocuments(tmp_path),
    )
    db = app.state.database
    urn = str(uuid4())
    token = app.state.jwt.create_access_token("admin", user_type_code="ADMIN", tenant_urn="test")
    async with app.router.lifespan_context(app):
        await migrate(db)
        assert await migrate(db) == []
        assert await app.state.logs.ready()
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
            headers={
                "X-Device-Fingerprint": DeviceHMAC.from_env().issue(),
                "X-Reference-ID": "test",
                "authorization": f"Bearer {token}",
            },
        ) as client:
            upload = await client.post(
                APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
                files={"file": ("confidential.txt", b"content")},
            )
            assert upload.status_code == 201
            read = await client.get(DOCUMENT_METADATA.url.format(urn=urn))
            assert read.status_code == 200
            correlation = UUID(read.headers["x-transaction-urn"])
            audit = await db.fetch_one(
                text("SELECT * FROM public.staff_access_log WHERE transaction_urn=:urn").bindparams(
                    urn=correlation
                )
            )
            assert str(audit["record_urn"]) == urn
            assert (audit["user_urn"], audit["tenant_urn"]) == ("admin", "test")
    try:
        summary = await db.fetch_one(
            text("SELECT * FROM public.transaction_log WHERE transaction_urn=:urn").bindparams(
                urn=correlation
            )
        )
        assert (summary["status"], summary["route"], summary["user_urn"]) == (
            200,
            DOCUMENT_METADATA.url,
            "admin",
        )
    finally:
        await db.disconnect()


@pytest.mark.asyncio
async def test_transaction_writer_continues_after_failure():
    """Verify that transaction writer continues after failure.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    repository = AsyncMock()
    repository.record_transactions.side_effect = [OSError("offline"), None]
    writer = TransactionLogWriter(repository)
    writer.MAX_BATCH = 1
    async with writer.running():
        writer.record({"status": 401})
        writer.record({"status": 200})
    assert repository.record_transactions.await_count == 2
    repository.record_transactions.assert_awaited_with([{"status": 200}])


@pytest.mark.asyncio
async def test_lost_transaction_summaries_are_counted():
    """Verify that lost transaction summaries are counted.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    repository = AsyncMock()
    repository.record_transactions.side_effect = OSError("offline")
    writer = TransactionLogWriter(repository)
    writer.MAX_QUEUED = 2
    before = metrics._COUNTERS["transaction_log_drops"]
    writer.record({"status": 200})  # no worker yet
    async with writer.running():
        for _ in range(3):  # the third exceeds the queue
            writer.record({"status": 200})
    # One offline, one overflow and a failed batch of two.
    assert metrics._COUNTERS["transaction_log_drops"] == before + 4
