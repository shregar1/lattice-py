"""Test upload behavior.

Run these cases with python -m pytest tests/test_upload.py.

Class:
    Storage: Provide a storage fixture for upload tests.

Method:
    client(tmp_path) (Iterator): Return client.
    test_contract(client) (None): Verify that contract.
    test_upload_and_duplicate(client, tmp_path) (None): Verify that upload and duplicate.
    test_identity(client, role, expected) (None): Verify that identity.
    test_wrong_token_type(client) (None): Verify that wrong token type.
    test_invalid_uploads(client, files, status) (None): Verify that invalid uploads.
    test_word_archives(client, method, damage, expected) (None): Verify that damaged Word archives are refused.
    test_word_archive_understated_size() (None): Verify that an understated size cannot exhaust memory.
    test_file_size(client, extra, expected) (None): Verify that file size.
    test_error_envelope(client) (None): Verify that error envelope.
    test_production_requires_settings() (None): Verify that production requires settings.
    test_missing_journeys(monkeypatch) (None): Verify that missing journeys.
    test_no_live_configuration(monkeypatch) (None): Verify that no live configuration.
    test_keyed_retry_survives_restart(client, tmp_path) (None): Verify that keyed retry survives restart.
    test_keyed_upload_busy_and_failure(client, tmp_path, monkeypatch) (None): Verify that keyed upload busy and failure.
    test_tenant_and_expiry_isolation(client, tmp_path) (None): Verify that tenant and expiry isolation.
    test_overlapping_requests_only_scan_once(client) (None): Verify that overlapping requests only scan once.

Var:
    None.

Example:
    None.
"""

import pytest
import struct
import tracemalloc
import zlib
from io import BytesIO
from uuid import uuid4
from zipfile import ZIP_BZIP2, ZIP_DEFLATED, ZIP_LZMA, ZIP_STORED, ZipFile

from fastapi.testclient import TestClient

from app import Application
from configurations.runtime import Settings
from constants.api.definition import APIDefinition, APIS
from constants.api.size import DOCUMENT_MAX_BYTES
from dtos.response.envelope import Envelope
from scripts.simulation import __main__ as simulation
from utilities.document.uploads import verify_document_type
from utilities.hmac import DeviceHMAC


class Storage:
    """Provide a storage fixture for upload tests.

    Attributes:
        objects (dict): Objects.
        writes (int): Writes.

    Methods:
        ready() (bool): Return ready for Storage.
        upload_bytes(key, data, content_type) (None): Upload bytes.
        delete_object(key) (None): Delete object.

    Example:
        None.
    """

    def __init__(self):
        """Initialize Storage.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self.objects = {}
        self.writes = 0

    async def ready(self):
        """Return ready for Storage.

        Args:
            None.

        Returns:
            bool: Whether the ready check succeeds.

        Raises:
            None.
        """
        return True

    async def upload_bytes(self, key, data, content_type):
        """Upload bytes.

        Args:
            key (Any): Lookup key for the requested entry.
            data (Any): Input data for this operation.
            content_type (str): Media type of the payload.

        Returns:
            None.

        Raises:
            None.
        """
        self.writes += 1
        self.objects[key] = (data, content_type)

    async def delete_object(self, key):
        """Delete object.

        Args:
            key (Any): Lookup key for the requested entry.

        Returns:
            None.

        Raises:
            None.
        """
        del self.objects[key]


def _url():
    """Return url.

    Args:
        None.

    Returns:
        Any: Url result.

    Raises:
        None.
    """
    return APIDefinition.DOCUMENT_UPLOAD.url.format(urn=uuid4())


@pytest.fixture
def client(tmp_path):
    """Return client.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        Iterator: Values yielded during client.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path), storage=Storage())
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        token = app.state.jwt.create_access_token("admin", user_type_code="ADMIN")
        client.headers.update({"authorization": f"Bearer {token}"})
        yield client


def test_contract(client):
    """Verify that contract.

    Args:
        client (Any): Client used to communicate with the underlying service.

    Returns:
        None.

    Raises:
        None.
    """
    schema = client.get("/openapi.json").json()
    operations = [op["operationId"] for path in schema["paths"].values() for op in path.values()]
    for api in APIS:
        assert operations.count(api.operation_id) == 1
        operation = schema["paths"][api.url][api.method.lower()]
        assert operation["security"]
        assert "multipart/form-data" in operation["requestBody"]["content"]
        for status, response in operation["responses"].items():
            example = response["content"]["application/json"]["example"]
            (api.response_model if status == "201" else Envelope[dict]).model_validate(example)


def test_upload_and_duplicate(client, tmp_path):
    """Verify that upload and duplicate.

    Args:
        client (Any): Client used to communicate with the underlying service.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    url = _url()
    files = {"file": ("subdir/abc.txt", b"hello", "application/octet-stream")}
    r = client.post(url, files=files, headers={"x-reference-id": "sample-id"})
    assert r.status_code == 201, r.text
    body = APIDefinition.DOCUMENT_UPLOAD.response_model.model_validate(r.json())
    assert body.reference_urn == "sample-id"
    assert body.transaction_urn == r.headers["x-transaction-urn"]
    assert body.data.urn in url and body.data.file_name == "abc.txt" and body.data.size_bytes == 5
    assert list(client.app.state.storage.objects.values()) == [(b"hello", "text/plain")]
    assert len(list(tmp_path.glob("*.json"))) == 1
    before = client.app.state.storage.objects.copy()
    assert client.post(url, files=files).status_code == 409
    assert before == client.app.state.storage.objects


@pytest.mark.parametrize(("role", "expected"), [(None, 401), ("USER", 403), ("", 403)])
def test_identity(client, role, expected):
    """Verify that identity.

    Args:
        client (Any): Client used to communicate with the underlying service.
        role (str): Access level assigned to the principal.
        expected (Any): Test fixture for expected.

    Returns:
        None.

    Raises:
        None.
    """
    client.headers.pop("authorization")
    if role is not None:
        token = client.app.state.jwt.create_access_token("user", user_type_code=role)
        client.headers.update({"authorization": f"Bearer {token}"})
    response = client.post(_url(), files={"file": ("test.txt", b"abc")})
    assert response.status_code == expected
    if expected == 401:
        assert response.headers["www-authenticate"] == "Bearer"
    assert client.app.state.storage.writes == 0


def test_wrong_token_type(client):
    """Verify that wrong token type.

    Args:
        client (Any): Client used to communicate with the underlying service.

    Returns:
        None.

    Raises:
        None.
    """
    token = client.app.state.jwt.create_refresh_token("admin", user_type_code="ADMIN")
    r = client.post(_url(), headers={"authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert client.app.state.storage.writes == 0


@pytest.mark.parametrize(
    ("files", "status"),
    [
        ({"file": ("wrong.pdf", b"hello")}, 400),
        ({"file": ("partial.pdf", b"%PDF-")}, 400),
        ({"file": ("partial.rtf", b"{\\rtf")}, 400),
        ({"file": ("empty.txt", b"")}, 400),
        ({"other": ("abc.txt", b"x")}, 422),
        ([("file", ("a.txt", b"x")), ("file", ("b.txt", b"y"))], 413),
    ],
)
def test_invalid_uploads(client, files, status):
    """Verify that invalid uploads.

    Args:
        client (Any): Client used to communicate with the underlying service.
        files (Any): Test fixture for files.
        status (Any): Outcome or current state of the operation.

    Returns:
        None.

    Raises:
        None.
    """
    r = client.post(_url(), files=files)
    assert r.status_code == status, r.text
    assert Envelope[dict].model_validate(r.json()).status == "FAILED"
    assert client.app.state.storage.writes == 0


def _word_archive(method, damage=None):
    """Return word archive.

    Args:
        method (int): ZIP compression method.
        damage (str | None): Part of the archive to corrupt.

    Returns:
        bytes: Minimal Word archive.

    Raises:
        None.
    """
    output = BytesIO()
    with ZipFile(output, "w", method) as archive:
        archive.writestr("[Content_Types].xml", "<a/>" * 200)
        archive.writestr("word/document.xml", "<b/>" * 200)
        archive.writestr("word/media/image.png", b"image" * 200)
        image = archive.getinfo("word/media/image.png").header_offset
    data = bytearray(output.getvalue())
    if damage in ("data", "image"):
        header = image if damage == "image" else 0
        name, extra = struct.unpack("<HH", data[header + 26 : header + 30])
        start = header + 30 + name + extra + 9
        data[start : start + 11] = bytes(byte ^ 0xFF for byte in data[start : start + 11])
    if damage == "offset":
        # A ZIP64 field can place the first entry beyond any addressable position.
        entry = data.index(b"PK\x01\x02")
        end = data.rindex(b"PK\x05\x06")
        name = struct.unpack("<H", data[entry + 28 : entry + 30])[0]
        field = struct.pack("<HHQ", 1, 8, 2**64 - 1)
        data[end + 12 : end + 16] = struct.pack("<L", end - entry + len(field))
        data[entry + 30 : entry + 32] = struct.pack("<H", len(field))
        data[entry + 42 : entry + 46] = b"\xff" * 4
        data[entry + 46 + name : entry + 46 + name] = field
    if damage == "shared":
        # Repeat the last entry. Its Unicode path field gives the copy a distinct name.
        entry = data.rindex(b"PK\x01\x02")
        end = data.rindex(b"PK\x05\x06")
        name = struct.unpack("<H", data[entry + 28 : entry + 30])[0]
        original = bytes(data[entry + 46 : entry + 46 + name])
        path = struct.pack("<BL", 1, zlib.crc32(original)) + b"word/media/copy.png"
        field = struct.pack("<HH", 0x7075, len(path)) + path
        copy = data[entry : entry + 46 + name] + field
        copy[30:32] = struct.pack("<H", len(field))
        count, total, size = struct.unpack("<HHL", data[end + 8 : end + 16])
        data[end + 8 : end + 16] = struct.pack("<HHL", count + 1, total + 1, size + len(copy))
        data[end:end] = copy
    return bytes(data)


@pytest.mark.parametrize(
    "method, damage, expected",
    [
        (ZIP_STORED, None, 201),
        (ZIP_DEFLATED, None, 201),
        (ZIP_DEFLATED, "data", 400),
        (ZIP_DEFLATED, "offset", 400),
        (ZIP_DEFLATED, "image", 400),
        (ZIP_STORED, "image", 400),
        (ZIP_DEFLATED, "shared", 400),
        (ZIP_BZIP2, None, 400),
        (ZIP_BZIP2, "data", 400),
        (ZIP_LZMA, None, 400),
        (ZIP_LZMA, "data", 400),
    ],
)
def test_word_archives(client, method, damage, expected):
    """Verify that damaged Word archives are refused.

    Args:
        client (Any): Client used to communicate with the underlying service.
        method (int): ZIP compression method.
        damage (str | None): Part of the archive to corrupt.
        expected (int): HTTP status the upload must return.

    Returns:
        None.

    Raises:
        None.
    """
    response = client.post(_url(), files={"file": ("a.docx", _word_archive(method, damage))})
    assert response.status_code == expected, response.text
    assert client.app.state.storage.writes == (expected == 201)


def test_word_archive_understated_size():
    """Verify that an understated size cannot exhaust memory.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    body = b"<b/>" * (16 * 1024 * 1024)
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<a/>")
        archive.writestr("word/document.xml", body)
    data = bytearray(output.getvalue())
    # Declare 100 bytes with their matching checksum in the central directory.
    entry = data.rindex(b"PK\x01\x02")
    data[entry + 16 : entry + 20] = struct.pack("<L", zlib.crc32(body[:100]))
    data[entry + 24 : entry + 28] = struct.pack("<L", 100)
    tracemalloc.start()
    try:
        verify_document_type(bytes(data), "a.docx")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 8 * 1024 * 1024


@pytest.mark.parametrize(("extra", "expected"), [(0, 201), (1, 413)])
def test_file_size(client, extra, expected):
    """Verify that file size.

    Args:
        client (Any): Client used to communicate with the underlying service.
        extra (Any): Test fixture for extra.
        expected (Any): Test fixture for expected.

    Returns:
        None.

    Raises:
        None.
    """
    data = b"a" * (DOCUMENT_MAX_BYTES + extra)
    r = client.post(_url(), files={"file": ("large.txt", data)})
    assert r.status_code == expected, r.text
    assert client.app.state.storage.writes == int(expected == 201)


def test_error_envelope(client):
    """Verify that error envelope.

    Args:
        client (Any): Client used to communicate with the underlying service.

    Returns:
        None.

    Raises:
        None.
    """
    url = APIDefinition.DOCUMENT_UPLOAD.url.format(urn="invalid")
    for r, status in [
        (client.post(url, files={"file": ("a.txt", b"abc")}), 422),
        (client.get("/missing"), 404),
        (client.get(_url()), 405),
    ]:
        assert r.status_code == status
        assert Envelope[dict].model_validate(r.json()).status == "FAILED"
        assert r.json()["transactionUrn"] == r.headers["x-transaction-urn"]
        if status == 405:
            assert "POST" in r.headers["allow"]
        if status == 422:
            assert r.json()["errors"][0]["field"] == "path.urn"
    assert client.app.state.storage.writes == 0


def test_production_requires_settings():
    """Verify that production requires settings.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    with pytest.raises(ValueError, match="DATABASE_URL"):
        Settings(environment="production")
    with pytest.raises(ValueError, match="JWT_SECRET"):
        Settings(environment="production", bucket="private", database_url="postgresql://localhost/test")
    with pytest.raises(ValueError, match="separate"):
        Settings(
            environment="production",
            bucket="private",
            database_url="postgresql://localhost/test",
            jwt_secret="x" * 48,
            refresh_secret="x" * 48,
        )


def test_missing_journeys(monkeypatch):
    """Verify that missing journeys.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setattr(simulation, "JOURNEYS", ())
    assert simulation.Simulation().run(strict=True) == 1


def test_no_live_configuration(monkeypatch):
    """Verify that no live configuration.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    for key in ("MONGO_URL", "DATABASE_URL", "STORAGE_BUCKET", "REDIS_URL", "RATE_LIMIT_REDIS_URL"):
        monkeypatch.setenv(key, "invalid")
    assert simulation.Simulation().run(strict=True) == 0


def test_keyed_retry_survives_restart(client, tmp_path):
    """Verify that keyed retry survives restart.

    Args:
        client (Any): Client used to communicate with the underlying service.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    url = _url()
    files = {"file": ("abc.txt", b"hello")}
    headers = {"Idempotency-Key": "once"}
    first = client.post(url, files=files, headers=headers)
    assert first.status_code == 201, first.text
    assert first.headers["Idempotency-Replayed"] == "false"
    storage = client.app.state.storage
    app = Application(Settings(local_directory=tmp_path), storage=storage)
    with TestClient(
        app,
        headers={
            "X-Device-Fingerprint": DeviceHMAC.from_env().issue(),
            "X-Reference-ID": "second",
            **headers,
        },
    ) as retry:
        token = app.state.jwt.create_access_token("admin", user_type_code="ADMIN")
        retry.headers.update({"authorization": f"Bearer {token}"})
        second = retry.post(url, files=files)
        assert second.status_code == 201, second.text
        assert second.headers["Idempotency-Replayed"] == "true"
        assert second.json()["data"] == first.json()["data"]
        assert second.headers["X-Reference-ID"] == "second"
        assert second.headers["X-Transaction-URN"] != first.headers["X-Transaction-URN"]
        assert retry.post(url, files={"file": ("abc.txt", b"changed")}).status_code == 409
        assert retry.post(url, files={"file": ("other.txt", b"hello")}).status_code == 409
        assert storage.writes == 1
        other = app.state.jwt.create_access_token("other", user_type_code="ADMIN")
        assert retry.post(url, headers={"authorization": f"Bearer {other}"}, files=files).status_code == 409
        assert len(storage.objects) == 1


def test_keyed_upload_busy_and_failure(client, tmp_path, monkeypatch):
    """Verify that keyed upload busy and failure.

    Args:
        client (Any): Client used to communicate with the underlying service.
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    url = _url()
    storage = client.app.state.storage
    upload = storage.upload_bytes
    started, resume = Event(), Event()

    async def fail(**kwargs):
        """Process fail.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            None.

        Raises:
            OSError: The operation reports OS error.
        """
        raise OSError

    async def pause(**kwargs):
        """Process pause.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        import asyncio

        started.set()
        await asyncio.to_thread(resume.wait, 5)
        await upload(**kwargs)

    def send():
        """Send test upload.

        Args:
            None.

        Returns:
            Any: Send result.

        Raises:
            None.
        """
        return client.post(url, files={"file": ("abc.txt", b"hello")}, headers={"Idempotency-Key": "once"})

    monkeypatch.setattr(storage, "upload_bytes", fail)
    assert send().status_code == 502
    monkeypatch.setattr(storage, "upload_bytes", pause)
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(send)
        try:
            assert started.wait(3)
            assert send().status_code == 409
        finally:
            resume.set()
        assert first.result().status_code == 201
    assert send().headers["Idempotency-Replayed"] == "true"
    assert storage.writes == 1


def test_tenant_and_expiry_isolation(client, tmp_path):
    """Verify that tenant and expiry isolation.

    Args:
        client (Any): Client used to communicate with the underlying service.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    import json
    from datetime import UTC, datetime, timedelta

    url = _url()

    def send(tenant):
        """Send test upload.

        Args:
            tenant (Any): Tenant.

        Returns:
            Any: Send result.

        Raises:
            None.
        """
        token = client.app.state.jwt.create_access_token("admin", user_type_code="ADMIN", tenant_urn=tenant)
        return client.post(
            url,
            files={"file": ("a.txt", b"hello")},
            headers={"authorization": f"Bearer {token}", "Idempotency-Key": "same-key"},
        )

    first = send("one")
    assert first.status_code == 201
    other = send("two")
    assert other.status_code == 409
    assert "Idempotency-Replayed" not in other.headers
    assert send("one").headers["Idempotency-Replayed"] == "true"
    (path,) = tmp_path.glob("*.json")
    record = json.loads(path.read_text())
    record["created_at"] = (datetime.now(UTC) - timedelta(hours=24)).isoformat()
    path.write_text(json.dumps(record))
    expired = send("one")
    assert expired.status_code == 409
    assert "Idempotency-Replayed" not in expired.headers


def test_overlapping_requests_only_scan_once(client):
    """Keep reads available during a blocked upload and reject an overlapping duplicate.

    Args:
        client (Any): Client used to communicate with the underlying service.

    Returns:
        None.

    Raises:
        None.
    """
    import asyncio
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from unittest.mock import AsyncMock

    started, release = Event(), Event()
    url = _url()

    async def slow_scan(data):
        """Process slow scan.

        Args:
            data (Any): Input data for this operation.

        Returns:
            None.

        Raises:
            None.
        """
        started.set()
        assert await asyncio.to_thread(release.wait, 10)

    scanner = AsyncMock()
    scanner.scan.side_effect = slow_scan
    client.app.state.scanner = scanner

    def send():
        """Send test upload.

        Args:
            None.

        Returns:
            Any: Send result.

        Raises:
            None.
        """
        return client.post(url, files={"file": ("a.txt", b"hello")}, headers={"Idempotency-Key": "same"})

    with ThreadPoolExecutor(max_workers=10) as pool:
        first = pool.submit(send)
        try:
            assert started.wait(5)
            paths = ("/health", "/ready") * 4
            reads = [
                pool.submit(client.get, path, headers={"x-reference-id": f"read-{index}"})
                for index, path in enumerate(paths)
            ]
            assert send().status_code == 409
            for index, future in enumerate(reads):
                response = future.result(timeout=5)
                assert response.status_code == 200
                assert response.headers["x-reference-id"] == f"read-{index}"
                if paths[index] == "/ready":
                    assert response.json() == {"status": "ready"}
            assert client.app.state.storage.writes == 0
        finally:
            release.set()
        assert first.result(timeout=10).status_code == 201
    assert send().headers["Idempotency-Replayed"] == "true"
    scanner.scan.assert_awaited_once()
    assert client.app.state.storage.writes == 1
    assert list(client.app.state.storage.objects.values()) == [(b"hello", "text/plain")]
    assert client.get("/ready").status_code == 200
