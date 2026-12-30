"""Exercise the operator commands against a local ASGI deployment with a fake bucket.

Run these cases with python -m pytest tests/test_release_integration.py.

Class:
    Bucket: Provide a bucket fixture for release integration tests.

Method:
    test_staging_rehearsal_with_mounted_api(monkeypatch) (None): Verify that staging rehearsal with mounted api.

Var:
    None.

Example:
    None.
"""

import httpx
import os
import pytest
import secrets
from io import BytesIO
from types import SimpleNamespace
from uuid import uuid4

from sqlalchemy import delete, select

from configurations.runtime import Settings
from migrations import migrate
from models.document import Document
from repositories.storage_binding import bind_storage
from scripts import verify_release
from utilities.storage.s3 import S3StorageUtility


class Bucket:
    """Provide a bucket fixture for release integration tests.

    Attributes:
        objects (dict): Objects.

    Methods:
        head_bucket(**options) (dict): Return head bucket for Bucket.
        put_object(Key, Body, **options) (dict): Return put object for Bucket.
        get_object(Key, **options) (dict): Get object.
        delete_object(Key, **options) (dict): Delete object.

    Example:
        None.
    """

    def __init__(self):
        """Initialize Bucket.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.objects = {}

    def head_bucket(self, **options):
        """Return head bucket for Bucket.

        Args:
            options (dict): Options controlling the operation.

        Returns:
            dict: Head bucket result for Bucket.

        Raises:
            None.
        """
        return {}

    def put_object(self, Key, Body, **options):
        """Return put object for Bucket.

        Args:
            Key (Any): Key.
            Body (Any): Body.
            options (dict): Options controlling the operation.

        Returns:
            dict: Put object result for Bucket.

        Raises:
            None.
        """
        self.objects[Key] = Body
        return {}

    def get_object(self, Key, **options):
        """Get object.

        Args:
            Key (Any): Key.
            options (dict): Options controlling the operation.

        Returns:
            dict: Object returned to the caller.

        Raises:
            None.
        """
        return {"Body": BytesIO(self.objects[Key])}

    def delete_object(self, Key, **options):
        """Delete object.

        Args:
            Key (Any): Key.
            options (dict): Options controlling the operation.

        Returns:
            dict: Delete object result for Bucket.

        Raises:
            None.
        """
        self.objects.pop(Key, None)
        return {}


@pytest.mark.asyncio
@pytest.mark.skipif(
    not (os.getenv("LATTICE_TEST_DATABASE_URL") and os.getenv("LATTICE_TEST_REDIS_URL")),
    reason="Needs disposable PostgreSQL and Redis",
)
async def test_staging_rehearsal_with_mounted_api(monkeypatch):
    """Verify that staging rehearsal with mounted api.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    bucket = Bucket()
    monkeypatch.setattr(S3StorageUtility, "_get_client", lambda self: bucket)
    monkeypatch.setenv("REDIS_PREFIX", f"release:{uuid4()}:")
    settings = Settings(
        environment="production",
        database_url=os.environ["LATTICE_TEST_DATABASE_URL"],
        rate_limit_url=os.environ["LATTICE_TEST_REDIS_URL"],
        jwt_secret=secrets.token_urlsafe(48),
        refresh_secret=secrets.token_urlsafe(48),
        metrics_token=secrets.token_urlsafe(48),
        bucket="test",
        document_read=True,
    )
    monkeypatch.setenv("LATTICE_STAGE", "staging")
    monkeypatch.setenv("LATTICE_INGRESS_URL", "https://local.test/lattice")
    monkeypatch.setattr(verify_release, "installed_digest", lambda: "a" * 64)
    monkeypatch.setattr(verify_release, "production_settings", lambda: settings)
    target = verify_release.production_app()
    db = target.state.database
    owner = str(uuid4())
    table = Document.__table__
    monkeypatch.delenv("STAGING_BASE_URL", raising=False)
    for role in ["ADMIN", "USER"]:
        monkeypatch.setenv(
            f"STAGING_{role}_TOKEN", target.state.jwt.create_access_token(owner, user_type_code=role)
        )

    await migrate(db)
    await bind_storage(db, settings.bucket)
    async with target.router.lifespan_context(target):
        await verify_release.preflight(settings)
        assert not bucket.objects

        def client(**kwargs):
            """Return client.

            Args:
                kwargs (dict): Additional keyword arguments.

            Returns:
                AsyncClient: Client result.

            Raises:
                None.
            """
            return httpx.AsyncClient(
                transport=httpx.ASGITransport(app=target, root_path="/lattice"), **kwargs
            )

        monkeypatch.setattr(verify_release, "httpx", SimpleNamespace(AsyncClient=client))
        try:
            await verify_release.staging(settings)
            await verify_release.staging(settings, load=6, concurrency=2, file_mib=1)
            rows = await db.fetch(select(table.c.storage_key).where(table.c.owner == owner))
            assert len(rows) == len(bucket.objects) == 7
            assert set(bucket.objects) == {row["storage_key"] for row in rows}
            with pytest.raises(RuntimeError, match="p95"):
                await verify_release.staging(settings, load=1, concurrency=1, max_p95_seconds=1e-12)
            with pytest.raises(RuntimeError, match="throughput"):
                await verify_release.staging(settings, load=1, concurrency=1, min_verified_per_second=1e12)
            with pytest.raises(ValueError, match="finite"):
                await verify_release.staging(settings, load=1, concurrency=1, max_p95_seconds=float("nan"))
        finally:
            await db.execute(delete(table).where(table.c.owner == owner))
