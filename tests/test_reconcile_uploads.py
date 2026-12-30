"""Test reconcile uploads behavior.

Run these cases with python -m pytest tests/test_reconcile_uploads.py.

Class:
    Inventory: Provide a inventory fixture for reconcile uploads tests.

Method:
    binding(monkeypatch) (Any): Return binding.
    bucket(binding) (Any): Return bucket.
    test_report_only_never_claims_or_deletes(bucket, capsys) (None): Verify that report only never claims or deletes.
    test_apply_skips_active_attempts_and_clears_absent_attempts(bucket) (None): Verify that apply skips active attempts and clears absent attempts.
    test_missing_committed_object_blocks_all_cleanup(bucket, capsys) (None): Verify that missing committed object blocks all cleanup.
    test_same_length_corruption_blocks_all_cleanup(bucket, capsys) (None): Verify that same length corruption blocks all cleanup.
    test_mismatched_storage_stops_before_lookup_or_cleanup(bucket, binding) (None): Verify that mismatched storage stops before lookup or cleanup.
    test_failed_delete_keeps_pending_attempt(bucket) (None): Verify that failed delete keeps pending attempt.

Var:
    None.

Example:
    None.
"""

import pytest
from contextlib import asynccontextmanager
from hashlib import sha256
from unittest.mock import AsyncMock

from repositories.storage_binding import StorageMismatch
from scripts.reconcile_uploads import reconcile


class Inventory:
    """Provide a inventory fixture for reconcile uploads tests.

    Attributes:
        postgres_database (Any): Postgres database.
        claims (list): Claims.
        cleared (list): Cleared.

    Methods:
        committed_objects() (Iterator): Return committed objects for Inventory.
        stale_keys(bucket) (Iterator): Return stale keys for Inventory.
        claim_cleanup(bucket, key) (Iterator): Claim cleanup.

    Example:
        None.
    """

    def __init__(self):
        """Initialize Inventory.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.postgres_database = object()
        self.claims = []
        self.cleared = []

    async def committed_objects(self):
        """Return committed objects for Inventory.

        Args:
            None.

        Returns:
            Iterator: Values yielded during committed objects.

        Raises:
            None.
        """
        yield "committed", sha256(b"hello").hexdigest()
        yield "legacy", None

    async def stale_keys(self, bucket):
        """Return stale keys for Inventory.

        Args:
            bucket (str): Object storage bucket.

        Returns:
            Iterator: Values yielded during stale keys.

        Raises:
            None.
        """
        assert bucket == "uploads"
        for key in ("stale", "busy", "absent"):
            yield key

    @asynccontextmanager
    async def claim_cleanup(self, bucket, key):
        """Claim cleanup.

        Args:
            bucket (str): Object storage bucket.
            key (Any): Lookup key for the requested entry.

        Returns:
            Iterator: Values yielded during claim cleanup.

        Raises:
            None.
        """
        self.claims.append(key)
        claimed = key != "busy"
        yield claimed
        if claimed:
            self.cleared.append(key)


@pytest.fixture
def binding(monkeypatch):
    """Return binding.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        Any: Check returned to the caller.

    Raises:
        None.
    """
    check = AsyncMock()
    monkeypatch.setattr("scripts.reconcile_uploads.require_binding", check)
    return check


@pytest.fixture
def bucket(binding):
    """Return bucket.

    Args:
        binding (Any): Binding.

    Returns:
        Any: Storage returned to the caller.

    Raises:
        None.
    """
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
    """Verify that report only never claims or deletes.

    Args:
        bucket (str): Object storage bucket.
        capsys (Any): Captured standard output and error streams.

    Returns:
        None.

    Raises:
        None.
    """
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
    """Verify that apply skips active attempts and clears absent attempts.

    Args:
        bucket (str): Object storage bucket.

    Returns:
        None.

    Raises:
        None.
    """
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 0
    bucket.delete_object.assert_awaited_once_with("stale")
    assert inventory.cleared == ["stale", "absent"]


@pytest.mark.asyncio
async def test_missing_committed_object_blocks_all_cleanup(bucket, capsys):
    """Verify that missing committed object blocks all cleanup.

    Args:
        bucket (str): Object storage bucket.
        capsys (Any): Captured standard output and error streams.

    Returns:
        None.

    Raises:
        None.
    """
    bucket.object_exists.side_effect = lambda key: key != "committed"
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 1
    assert "missing-object committed" in capsys.readouterr().out
    bucket.delete_object.assert_not_awaited()
    assert not inventory.claims


@pytest.mark.asyncio
async def test_same_length_corruption_blocks_all_cleanup(bucket, capsys):
    """Verify that same length corruption blocks all cleanup.

    Args:
        bucket (str): Object storage bucket.
        capsys (Any): Captured standard output and error streams.

    Returns:
        None.

    Raises:
        None.
    """
    bucket.object_sha256.return_value = sha256(b"world").hexdigest()
    inventory = Inventory()
    assert await reconcile(inventory, bucket, apply=True) == 1
    assert "checksum-mismatch committed" in capsys.readouterr().out
    bucket.delete_object.assert_not_awaited()
    assert not inventory.claims


@pytest.mark.asyncio
async def test_mismatched_storage_stops_before_lookup_or_cleanup(bucket, binding):
    """Verify that mismatched storage stops before lookup or cleanup.

    Args:
        bucket (str): Object storage bucket.
        binding (Any): Test fixture for binding.

    Returns:
        None.

    Raises:
        None.
    """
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
    """Verify that failed delete keeps pending attempt.

    Args:
        bucket (str): Object storage bucket.

    Returns:
        None.

    Raises:
        None.
    """
    inventory = Inventory()
    bucket.delete_object.return_value = False
    with pytest.raises(RuntimeError, match="refused deletion"):
        await reconcile(inventory, bucket, apply=True)
    assert not inventory.cleared
