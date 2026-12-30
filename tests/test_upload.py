from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from application import create_app
from configurations.runtime import Settings
from constants.api.definition import APIS, APIDefinition
from constants.api.size import DOCUMENT_MAX_BYTES
from dtos.response.envelope import Envelope
from scripts.simulation import __main__ as simulation
from utilities.hmac import DeviceHMAC


class Storage:
    def __init__(self):
        self.objects = {}
        self.writes = 0

    async def ready(self):
        return True

    async def upload_bytes(self, key, data, content_type):
        self.writes += 1
        self.objects[key] = (data, content_type)

    async def delete_object(self, key):
        del self.objects[key]


def _url():
    return APIDefinition.DOCUMENT_UPLOAD.url.format(urn=uuid4())


@pytest.fixture
def client(tmp_path):
    app = create_app(Settings(local_directory=tmp_path), storage=Storage())
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        token = app.state.jwt.create_access_token("admin", user_type_code="ADMIN")
        client.headers.update({"authorization": f"Bearer {token}"})
        yield client


def test_contract(client):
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
    r = client.post(_url(), files=files)
    assert r.status_code == status, r.text
    assert Envelope[dict].model_validate(r.json()).status == "FAILED"
    assert client.app.state.storage.writes == 0


@pytest.mark.parametrize(("extra", "expected"), [(0, 201), (1, 413)])
def test_file_size(client, extra, expected):
    data = b"a" * (DOCUMENT_MAX_BYTES + extra)
    r = client.post(_url(), files={"file": ("large.txt", data)})
    assert r.status_code == expected, r.text
    assert client.app.state.storage.writes == int(expected == 201)


def test_error_envelope(client):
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
    monkeypatch.setattr(simulation, "JOURNEYS", ())
    assert simulation.Simulation().run(strict=True) == 1


def test_no_live_configuration(monkeypatch):
    for key in ("MONGO_URL", "DATABASE_URL", "STORAGE_BUCKET", "REDIS_URL", "RATE_LIMIT_REDIS_URL"):
        monkeypatch.setenv(key, "invalid")
    assert simulation.Simulation().run(strict=True) == 0


def test_keyed_retry_survives_restart(client, tmp_path):
    url = _url()
    files = {"file": ("abc.txt", b"hello")}
    headers = {"Idempotency-Key": "once"}
    first = client.post(url, files=files, headers=headers)
    assert first.status_code == 201, first.text
    assert first.headers["Idempotency-Replayed"] == "false"
    storage = client.app.state.storage
    app = create_app(Settings(local_directory=tmp_path), storage=storage)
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
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    url = _url()
    storage = client.app.state.storage
    upload = storage.upload_bytes
    started, resume = Event(), Event()

    async def fail(**kwargs):
        raise OSError

    async def pause(**kwargs):
        import asyncio

        started.set()
        await asyncio.to_thread(resume.wait, 5)
        await upload(**kwargs)

    def send():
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
    import json
    from datetime import UTC, datetime, timedelta

    url = _url()

    def send(tenant):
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
    import asyncio
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from unittest.mock import AsyncMock

    started, release = Event(), Event()
    url = _url()

    async def slow_scan(data):
        started.set()
        assert await asyncio.to_thread(release.wait, 10)

    scanner = AsyncMock()
    scanner.scan.side_effect = slow_scan
    client.app.state.scanner = scanner

    def send():
        return client.post(url, files={"file": ("a.txt", b"hello")}, headers={"Idempotency-Key": "same"})

    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(send)
        try:
            assert started.wait(5)
            assert send().status_code == 409
        finally:
            release.set()
        assert first.result().status_code == 201
    assert send().headers["Idempotency-Replayed"] == "true"
    scanner.scan.assert_awaited_once()
    assert client.app.state.storage.writes == 1
