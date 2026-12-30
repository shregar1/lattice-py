"""Test upload failures behavior.

Run these cases with python -m pytest tests/test_upload_failures.py.

Class:
    None.

Method:
    request_dto() (Iterator): Request dto.
    test_cancellation_waits_for_pending_commit(request_dto) (None): Verify that cancellation waits for pending commit.
    test_unknown_commit_outcome_preserves_blob(request_dto, error) (None): Verify that unknown commit outcome preserves blob.
    test_duplicate_cleanup_failure_preserves_conflict_and_counts_failure(request_dto, monkeypatch) (None): Verify that duplicate cleanup failure preserves conflict and counts failure.
    test_lost_commit_acknowledgement_keeps_blob_for_reconciliation(request_dto) (None): Verify that lost commit acknowledgement keeps blob for reconciliation.
    test_failure_does_not_return_provider_details(tmp_path) (None): Verify that failure does not return provider details.

Var:
    None.

Example:
    None.
"""

import asyncio
import pytest
from io import BytesIO
from unittest.mock import AsyncMock
from uuid import uuid4

from fastapi import UploadFile
from fastapi.testclient import TestClient
from sqlalchemy.exc import DBAPIError

from app import Application
from configurations.runtime import Settings
from dtos.request.document.upload import UploadDocumentRequestDTO
from exceptions.app import ConflictException
from services.upload import UploadService
from tests.test_upload import Storage, _url
from utilities.hmac import DeviceHMAC
from utilities.request.context import clear_request_context, set_request_context


@pytest.fixture
def request_dto():
    """Request dto.

    Args:
        None.

    Returns:
        Iterator: Values yielded during request dto.

    Raises:
        None.
    """
    set_request_context(user_urn="administrator")
    try:
        yield UploadDocumentRequestDTO(
            urn=uuid4(), file=UploadFile(filename="file.txt", file=BytesIO(b"hello"))
        )
    finally:
        clear_request_context()


@pytest.mark.asyncio
async def test_cancellation_waits_for_pending_commit(request_dto):
    """Verify that cancellation waits for pending commit.

    Args:
        request_dto (Any): Test fixture for request dto.

    Returns:
        None.

    Raises:
        None.
    """
    storage = Storage()
    pending, finish = asyncio.Event(), asyncio.Event()
    committed = []

    async def record(**values):
        """Record test upload failures.

        Args:
            values (dict): Values.

        Returns:
            None.

        Raises:
            None.
        """
        pending.set()
        await finish.wait()
        committed.append(values["storage_key"])

    records = AsyncMock()
    records.record.side_effect = record
    task = asyncio.create_task(UploadService(storage, records).run(request_dto))
    await asyncio.wait_for(pending.wait(), 2)
    task.cancel()
    await asyncio.sleep(0)
    task.cancel()
    await asyncio.sleep(0)
    assert not task.done()
    finish.set()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert len(committed) == 1
    assert committed == list(storage.objects)


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [asyncio.CancelledError(), TimeoutError(), RuntimeError("unknown")])
async def test_unknown_commit_outcome_preserves_blob(request_dto, error):
    """Verify that unknown commit outcome preserves blob.

    Args:
        request_dto (Any): Test fixture for request dto.
        error (Any): Failure to report or translate.

    Returns:
        None.

    Raises:
        None.
    """
    storage = Storage()
    records = AsyncMock()
    committed = []

    async def lost_acknowledgement(**values):
        """Process lost acknowledgement.

        Args:
            values (dict): Values.

        Returns:
            None.

        Raises:
            None.
        """
        committed.append(values["storage_key"])
        raise error

    records.record.side_effect = lost_acknowledgement
    with pytest.raises(type(error)):
        await UploadService(storage, records).run(request_dto)
    assert committed == list(storage.objects)


@pytest.mark.asyncio
async def test_duplicate_cleanup_failure_preserves_conflict_and_counts_failure(request_dto, monkeypatch):
    """Verify that duplicate cleanup failure preserves conflict and counts failure.

    Args:
        request_dto (Any): Test fixture for request dto.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    storage, records = AsyncMock(), AsyncMock()
    records.record.side_effect = ConflictException("duplicate")
    storage.delete_object.return_value = False
    counters = []
    monkeypatch.setattr("services.upload.increment", counters.append)
    with pytest.raises(ConflictException):
        await UploadService(storage, records).run(request_dto)
    storage.delete_object.assert_awaited_once()
    assert counters == ["upload_cleanup_failures"]


@pytest.mark.asyncio
async def test_lost_commit_acknowledgement_keeps_blob_for_reconciliation(request_dto):
    """Verify that lost commit acknowledgement keeps blob for reconciliation.

    Args:
        request_dto (Any): Test fixture for request dto.

    Returns:
        None.

    Raises:
        None.
    """
    storage = Storage()
    records = AsyncMock()
    records.record.side_effect = DBAPIError("INSERT", {}, ConnectionError(), connection_invalidated=True)
    with pytest.raises(DBAPIError):
        await UploadService(storage, records).run(request_dto)
    assert len(storage.objects) == 1


def test_failure_does_not_return_provider_details(tmp_path):
    """Verify that failure does not return provider details.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    storage, records = AsyncMock(), AsyncMock()
    storage.upload_bytes.side_effect = OSError("private storage details")
    app = Application(Settings(local_directory=tmp_path), storage=storage, records=records)
    token = app.state.jwt.create_access_token("admin", user_type_code="ADMIN")
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        response = client.post(
            _url(), files={"file": ("file.txt", b"hello")}, headers={"authorization": f"Bearer {token}"}
        )
    assert response.status_code == 502
    assert "private storage details" not in response.text
    assert response.json()["responseKey"] == "BAD_GATEWAY"
    records.record.assert_not_awaited()
