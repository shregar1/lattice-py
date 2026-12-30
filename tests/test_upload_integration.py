"""Verify the production HTTP to PostgreSQL path against a disposable database.

Run these cases with python -m pytest tests/test_upload_integration.py.

Class:
    None.

Method:
    test_concurrent_uploads_commit_one_document(keyed) (None): Verify that concurrent uploads commit one document.
    test_real_commit_with_missing_acknowledgement_preserves_object(monkeypatch, keyed) (None): Verify that real commit with missing acknowledgement preserves object.

Var:
    URL (Any): Named value for url.

Example:
    None.
"""

import asyncio
import hashlib
import httpx
import os
import pytest
import secrets
from uuid import uuid4

from sqlalchemy import delete, select

from app import Application
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from migrations import migrate
from models.document import Document
from tests.test_upload import Storage
from utilities.hmac import DeviceHMAC

URL = os.getenv("LATTICE_TEST_DATABASE_URL")


@pytest.mark.skipif(not URL, reason="No disposable PostgreSQL configured")
@pytest.mark.asyncio
@pytest.mark.parametrize("keyed", [False, True])
async def test_concurrent_uploads_commit_one_document(keyed):
    """Verify that concurrent uploads commit one document.

    Args:
        keyed (Any): Test fixture for keyed.

    Returns:
        None.

    Raises:
        None.
    """
    assert URL
    settings = Settings(
        environment="production",
        jwt_secret=secrets.token_urlsafe(48),
        refresh_secret=secrets.token_urlsafe(48),
        database_url=URL,
        bucket="test",
    )
    storage = Storage()
    app = Application(settings, storage=storage)
    urn = uuid4()
    token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN")
    url = APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn)
    table = Document.__table__
    db = app.state.records.postgres_database
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
            headers={
                "X-Device-Fingerprint": DeviceHMAC.from_env().issue(),
                "X-Reference-ID": "test",
                "authorization": f"Bearer {token}",
            },
        ) as client,
    ):
        await migrate(db)
        try:
            assert (await client.get("/ready")).status_code == 200
            assert (await client.get("/docs")).status_code == 404
            if keyed:
                client.headers["Idempotency-Key"] = "concurrent"
            responses = await asyncio.gather(
                *(
                    client.post(url, files={"file": ("receipt.txt", data, "text/plain")})
                    for data in (b"abc", b"defgh")
                )
            )
            assert sorted(r.status_code for r in responses) == [201, 409]
            rows = await db.fetch(select(table).where(table.c.urn == urn))
            assert len(rows) == len(storage.objects) == 1
            if keyed:
                assert storage.writes == 1
            row = rows[0]
            assert row["owner"] == "owner"
            assert row["size_bytes"] == len(storage.objects[row["storage_key"]][0])
            assert row["sha256"] == hashlib.sha256(storage.objects[row["storage_key"]][0]).hexdigest()
        finally:
            await db.execute(delete(table).where(table.c.urn == urn))


@pytest.mark.skipif(not URL, reason="No disposable PostgreSQL configured")
@pytest.mark.asyncio
@pytest.mark.parametrize("keyed", [False, True])
async def test_real_commit_with_missing_acknowledgement_preserves_object(monkeypatch, keyed):
    """Verify that real commit with missing acknowledgement preserves object.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        keyed (Any): Test fixture for keyed.

    Returns:
        None.

    Raises:
        None.
    """
    from contextlib import asynccontextmanager

    assert URL
    storage = Storage()
    storage.bucket = "disposable"
    app = Application(Settings(database_url=URL), storage=storage)
    repo = app.state.records
    db = repo.postgres_database
    attempt = repo.attempt
    urn = uuid4()

    @asynccontextmanager
    async def lost_acknowledgement(*args):
        """Return lost acknowledgement.

        Args:
            args (tuple): Additional positional arguments.

        Returns:
            Iterator: Values yielded during lost acknowledgement.

        Raises:
            TimeoutError: Deliberately lost the committed response.
        """
        async with attempt(*args):
            yield
        raise TimeoutError("deliberately lost the committed response")

    table = Document.__table__
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"},
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as client,
    ):
        await migrate(db)
        if keyed:
            client.headers["Idempotency-Key"] = "lost-ack"
        monkeypatch.setattr(repo, "attempt", lost_acknowledgement)
        token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN", tenant_urn="tenant")
        url = APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn)

        async def send():
            """Send test upload integration.

            Args:
                None.

            Returns:
                Any: Send result.

            Raises:
                None.
            """
            return await client.post(
                url, files={"file": ("doc.txt", b"original")}, headers={"authorization": f"Bearer {token}"}
            )

        try:
            assert (await send()).status_code == 500
            rows = await db.fetch(select(table).where(table.c.urn == urn))
            assert len(rows) == 1 and rows[0]["tenant_urn"] == "tenant"
            expected = {rows[0]["storage_key"]: (b"original", "text/plain")}
            assert storage.objects == expected
            monkeypatch.setattr(repo, "attempt", attempt)
            retry = await send()
            assert retry.status_code == (201 if keyed else 409)
            if keyed:
                assert retry.headers["Idempotency-Replayed"] == "true"
                assert storage.writes == 1
            assert storage.objects == expected
        finally:
            await db.execute(delete(table).where(table.c.urn == urn))
