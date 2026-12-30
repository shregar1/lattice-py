import pytest
from contextlib import asynccontextmanager
from hashlib import sha256
from unittest.mock import AsyncMock

from repositories.storage_binding import StorageMismatch
from scripts.reconcile_uploads import reconcile


class Inventory:
    def __init__(self):
        self.postgres_database = object()
        self.claims = []
        self.cleared = []

    async def committed_objects(self):
        yield "committed", sha256(b"hello").hexdigest()
        yield "legacy", None

    async def stale_keys(self, bucket):
        assert bucket == "uploads"
        for key in ("stale", "busy", "absent"):
            yield key

    @asynccontextmanager
    async def claim_cleanup(self, bucket, key):
        self.claims.append(key)
        claimed = key != "busy"
        yield claimed
        if claimed:
            self.cleared.append(key)


@pytest.fixture
def binding(monkeypatch):
    check = AsyncMock()
    monkeypatch.setattr("scripts.reconcile_uploads.require_binding", check)
    return check


@pytest.fixture
def bucket(binding):
    storage = AsyncMock()
    storage.bucket = "uploads"
    storage.endpoint_url = "https://storage.example.org"
    storage.ready.return_value = True
    storage.object_exists.side_effect = lambda key: key != "absent"
    storage.object_sha256.return_value = sha256(b"hello").hexdigest()
    storage.delete_object.return_value = True
    return storage


@pytest.mark.asyncio
async def test_report_only_never_claims_or_deletes(bucket, capsys):
    inventory = Inventory()
    assert await reconcile(inventory, bucket) == 1
    output = capsys.readouterr().out
    assert "stale-candidate stale object-present" in output
    assert "legacy=1" in output
    bucket.object_sha256.assert_awaited_once_with("committed")
    assert not inventory.claims
    bucket.delete_object.assert_not_awaited()


@pytest.mark.asyncio
async def test_apply_skips_active_attempts_and_clears_absent_attempts(bucket):
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 0
    bucket.delete_object.assert_awaited_once_with("stale")
    assert inventory.cleared == ["stale", "absent"]


@pytest.mark.asyncio
async def test_missing_committed_object_blocks_all_cleanup(bucket, capsys):
    bucket.object_exists.side_effect = lambda key: key != "committed"
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 1
    assert "missing-object committed" in capsys.readouterr().out
    bucket.delete_object.assert_not_awaited()
    assert not inventory.claims


@pytest.mark.asyncio
async def test_same_length_corruption_blocks_all_cleanup(bucket, capsys):
    bucket.object_sha256.return_value = sha256(b"world").hexdigest()
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 1
    assert "checksum-mismatch committed" in capsys.readouterr().out
    bucket.delete_object.assert_not_awaited()
    assert not inventory.claims


@pytest.mark.asyncio
async def test_mismatched_storage_stops_before_lookup_or_cleanup(bucket, binding):
    binding.side_effect = StorageMismatch()
    inventory = Inventory()
    with pytest.raises(StorageMismatch):
        await reconcile(inventory, bucket, apply=True)
    binding.assert_awaited_once_with(inventory.postgres_database, bucket.bucket, bucket.endpoint_url)
    bucket.ready.assert_not_awaited()
    bucket.object_exists.assert_not_awaited()
    bucket.delete_object.assert_not_awaited()
    assert not inventory.claims


@pytest.mark.asyncio
async def test_failed_delete_keeps_pending_attempt(bucket):
    inventory = Inventory()
    bucket.delete_object.return_value = False
    with pytest.raises(RuntimeError, match="refused deletion"):
        await reconcile(inventory, bucket, apply=True)
    assert not inventory.cleared
