import hashlib
import os
from io import BytesIO
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import text

from application import create_app
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from migrations import migrate
from repositories.upload import UploadRepository
from scripts.bind_storage import provision
from tests.test_database_integration import sample
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.hmac import DeviceHMAC
from utilities.storage.binding import StorageMismatch, bind_storage, require_binding, storage_identity
from utilities.storage.s3 import S3StorageUtility

URL = os.environ.get("LATTICE_TEST_DATABASE_URL")


def test_storage_identity_rejects_missing_bucket_and_url_credentials():
    assert storage_identity("test", "https://STORE.test/path/") == storage_identity(
        "test", "https://store.test/path"
    )
    for bucket, endpoint in (
        ("", None),
        ("test", "https://user:secret@store.test"),
        ("test", "https://store.test/?a=b"),
        ("test", "file:///tmp"),
        ("test", "https://store.test/#fragment"),
    ):
        with pytest.raises(ValueError):
            storage_identity(bucket, endpoint)


@pytest.mark.asyncio
async def test_checksum_closes_body_and_uses_streamed_reads():
    data = b"a" * (1024 * 1024 + 1)
    body = BytesIO(data)
    storage = S3StorageUtility(bucket="documents")
    storage._client = Mock()
    storage._client.get_object.return_value = {"Body": body}
    assert await storage.object_sha256("doc") == hashlib.sha256(data).hexdigest()
    assert body.closed
    storage._client.get_object.assert_called_once_with(Bucket="documents", Key="doc")
    await storage.close()


@pytest.mark.asyncio
@pytest.mark.skipif(not URL, reason="No disposable PostgreSQL configured")
async def test_provision_checks_inventory_and_refuses_rebinding():
    db = PostgresDatabaseUtility(URL)
    store = AsyncMock()
    store.bucket, store.endpoint_url = "docs", "https://storage.example.test"
    store.ready.return_value = True
    store.object_exists.return_value = True
    digest = hashlib.sha256(b"first").hexdigest()
    try:
        await migrate(db)
        async with db.transaction() as connection:
            # This test rolls back its fixture, including any pre-existing binding.
            await connection.exec_driver_sql("DELETE FROM public.lattice_storage")
            await connection.exec_driver_sql("DELETE FROM public.document")
            repo = UploadRepository(postgres_database=db, storage=store)
            await repo.record(**sample(), sha256=digest)
            assert not await repo.ready()
            store.object_exists.return_value = False
            with pytest.raises(RuntimeError, match="missing"):
                await provision(db, store)
            store.object_exists.return_value = True
            store.object_sha256.return_value = "b" * 64
            with pytest.raises(RuntimeError, match="different"):
                await provision(db, store)
            assert not await db.fetch_one(text("SELECT 1 FROM public.lattice_storage"))
            store.object_sha256.return_value = digest
            assert await provision(db, store) == 1
            assert await provision(db, store) == 1
            assert await repo.ready()
            for bucket, endpoint in (("other", store.endpoint_url), ("docs", None)):
                with pytest.raises(StorageMismatch):
                    await bind_storage(db, bucket, endpoint)
            await require_binding(db, store.bucket, store.endpoint_url)
            await connection.exec_driver_sql("UPDATE public.lattice_storage SET database_name = 'another'")
            assert not await repo.ready()
            await connection.rollback()
    finally:
        await db.disconnect()


@pytest.mark.asyncio
@pytest.mark.skipif(not URL, reason="No disposable PostgreSQL configured")
async def test_wrong_bucket_rejects_http_upload_even_without_readiness_probe(monkeypatch):
    app = create_app(
        Settings(
            environment="production",
            bucket="other-" + uuid4().hex,
            database_url=URL,
            jwt_secret="a" * 48,
            refresh_secret="b" * 48,
        )
    )
    store = app.state.storage
    monkeypatch.setattr(store, "ready", AsyncMock(return_value=True))
    monkeypatch.setattr(store, "upload_bytes", AsyncMock())
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"},
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as client,
    ):
        db = app.state.database
        await migrate(db)
        await bind_storage(db, "test")
        assert (await client.get("/ready")).status_code == 503
        token = app.state.jwt.create_access_token("owner", user_type_code="ADMIN")
        urn = uuid4()
        result = await client.post(
            APIDefinition.DOCUMENT_UPLOAD.url.format(urn=urn),
            files={"file": ("test.txt", b"test")},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert result.status_code == 502
        store.upload_bytes.assert_not_awaited()
        assert not await db.fetch_one(
            text("SELECT 1 FROM public.upload_attempt WHERE urn = :urn").bindparams(urn=urn)
        )
