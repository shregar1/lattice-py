"""Test release behavior.

Run these cases with python -m pytest tests/test_release.py.

Class:
    None.

Method:
    auth(app, subject='owner', role='ADMIN', **claims) (dict): Return auth.
    test_rotate_signing_keys() (None): Verify that rotate signing keys.
    test_s3_probe_single_flight_after_timeouts() (None): Verify that s3 probe single flight after timeouts.
    test_metrics_are_private_and_aggregate(tmp_path) (None): Verify that metrics are private and aggregate.
    test_scanner_protocol(tmp_path, monkeypatch) (None): Verify that scanner protocol.
    test_no_unscanned_writes(tmp_path) (None): Verify that no unscanned writes.
    test_optional_metadata_enforces_owner_tenant_and_agent(tmp_path, monkeypatch) (None): Verify that optional metadata enforces owner tenant and agent.

Var:
    None.

Example:
    None.
"""

import asyncio
import jwt
import pytest
import secrets
import threading
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from fastapi.testclient import TestClient

from app import Application
from configurations.runtime import Settings
from constants.api.definition import APIDefinition
from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from dtos.configuration.auth.agent import AgentConfigurationDTO
from exceptions.app import BadInputException
from utilities.document.scanner import DocumentScanner, ScanUnavailable
from utilities.hmac import DeviceHMAC


def auth(app, subject="owner", role="ADMIN", **claims):
    """Return auth.

    Args:
        app (Any): Application that owns the request lifecycle.
        subject (str): Subject.
        role (str): Access level assigned to the principal.
        claims (dict): Claims.

    Returns:
        dict: Auth result.

    Raises:
        None.
    """
    token = app.state.jwt.create_access_token(subject, user_type_code=role, **claims)
    return {"Authorization": f"Bearer {token}"}


def test_rotate_signing_keys():
    """Verify that rotate signing keys.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    old = UtilityDependency(Utility.JWT).resolve("a" * 40, "b" * 40)
    both = UtilityDependency(Utility.JWT).resolve(
        "c" * 40, "d" * 40, previous_secret=old.secret, previous_refresh_secret=old.refresh_secret
    )
    current = UtilityDependency(Utility.JWT).resolve(both.secret, both.refresh_secret)
    assert both.decode_access_token(old.create_access_token("alice"))["sub"] == "alice"
    assert both.decode_refresh_token(old.create_refresh_token("alice"))["sub"] == "alice"
    assert current.decode_access_token(both.create_access_token("alice"))["sub"] == "alice"
    with pytest.raises(jwt.InvalidTokenError):
        current.decode_access_token(old.create_access_token("alice"))
    with pytest.raises(jwt.InvalidTokenError):
        both.decode_access_token(old.create_refresh_token("alice"))
    with pytest.raises(ValueError, match="separate"):
        Settings(
            environment="production",
            jwt_secret="a" * 40,
            refresh_secret="b" * 40,
            previous_secret="b" * 40,
            database_url="postgresql://localhost/test",
            bucket="private",
        )


@pytest.mark.asyncio
async def test_s3_probe_single_flight_after_timeouts():
    """Verify that s3 probe single flight after timeouts.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    started = threading.Event()
    finish = threading.Event()

    def slow(**_):
        """Process slow.

        Args:
            _ (dict): _.

        Returns:
            None.

        Raises:
            None.
        """
        started.set()
        finish.wait(5)

    store = UtilityDependency(Utility.STORAGE_S3).resolve(bucket="test")
    store._client = Mock()
    store._client.head_bucket.side_effect = slow
    requests = [asyncio.create_task(store.ready()) for _ in range(4)]
    try:
        assert await asyncio.to_thread(started.wait, 2)
        for task in requests:
            task.cancel()
        await asyncio.gather(*requests, return_exceptions=True)
        probe = asyncio.create_task(store.ready())
        await asyncio.sleep(0)
        assert store._client.head_bucket.call_count == 1
    finally:
        finish.set()
    assert await probe
    assert store._client.head_bucket.call_count == 1
    assert await store.ready()
    assert store._client.head_bucket.call_count == 2
    await store.close()


def test_metrics_are_private_and_aggregate(tmp_path):
    """Verify that metrics are private and aggregate.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    token = secrets.token_urlsafe(40)
    app = Application(Settings(local_directory=tmp_path, metrics_token=token))
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/metrics").status_code == 401
        assert client.get("/metrics", headers=auth(app)).status_code == 401
        result = client.get("/metrics", headers={"Authorization": f"Bearer {token}"})
        assert result.status_code == 200 and token not in result.text
        assert 'lattice_http_request_duration_seconds_bucket{le="+Inf"}' in result.text
        assert "lattice_http_2xx_total" in result.text
        assert "lattice_upload_uncertain_commits_total" in result.text


@pytest.mark.asyncio
async def test_scanner_protocol(tmp_path, monkeypatch):
    """Verify that scanner protocol.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    scanner = DocumentScanner(tmp_path / "socket")
    writer = Mock(drain=AsyncMock(), wait_closed=AsyncMock())
    reader = AsyncMock()
    reader.readuntil.side_effect = [
        b"PONG\0",
        b"stream: OK\0",
        b"stream: rejected FOUND\0",
        b"stream: ERROR\0",
        TimeoutError(),
    ]
    monkeypatch.setattr(asyncio, "open_unix_connection", AsyncMock(return_value=(reader, writer)))
    assert await scanner.ready()
    await scanner.scan(b"hello")
    assert (
        b"".join(bytes(call.args[0]) for call in writer.write.call_args_list)
        == b"zPING\0zINSTREAM\0\0\0\0\x05hello\0\0\0\0"
    )
    with pytest.raises(BadInputException):
        await scanner.scan(b"rejected")
    for _ in range(2):
        with pytest.raises(ScanUnavailable):
            await scanner.scan(b"file")
    assert writer.close.call_count == 5


def test_no_unscanned_writes(tmp_path):
    """Verify that no unscanned writes.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    app = Application(Settings(local_directory=tmp_path, scanner_socket=tmp_path / "clamd"))
    app.state.scanner = AsyncMock()
    app.state.scanner.ready.return_value = False
    app.state.scanner.scan.side_effect = [ScanUnavailable("offline"), BadInputException("blocked")]
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        assert client.get("/ready").status_code == 503
        for status in (503, 400):
            result = client.post(
                APIDefinition.DOCUMENT_UPLOAD.url.format(urn=uuid4()),
                headers=auth(app),
                files={"file": ("one.txt", b"hello")},
            )
            assert result.status_code == status, result.text
        assert not list(tmp_path.glob("*.bin"))


def test_optional_metadata_enforces_owner_tenant_and_agent(tmp_path, monkeypatch):
    """Verify that optional metadata enforces owner tenant and agent.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    agent = "DOCUMENT_READER"
    keys = UtilityDependency(Utility.KEY).resolve()
    first, second = keys.generate(), keys.generate()
    config = AgentConfigurationDTO.model_validate(
        {
            "mcp_key_hash": keys.hash(second),
            "agents": {
                agent: {
                    "key_hash": keys.hash(first),
                    "access": {"read": True, "write": False, "delete": False},
                    "tags": ["DOCUMENT"],
                }
            },
        }
    )
    monkeypatch.setattr(
        "middlewares.access.agent.AgentConfiguration.get_instance", lambda: SimpleNamespace(config=config)
    )
    app = Application(Settings(local_directory=tmp_path, document_read=True))
    with TestClient(
        app, headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"}
    ) as client:
        owner = auth(app, tenant_urn="t")
        upload = APIDefinition.DOCUMENT_UPLOAD.url.format(urn=uuid4())
        url = upload.removesuffix("/upload")
        assert client.post(upload, headers=owner, files={"file": ("one.txt", b"hello")}).status_code == 201
        for headers in (auth(app, "other", tenant_urn="t"), auth(app), auth(app, tenant_urn="different")):
            assert client.get(url, headers=headers).status_code == 404
        assert client.get(url, headers=auth(app, role="USER", tenant_urn="t")).status_code == 403
        assert client.get(url, headers=owner).status_code == 200
        tool = {
            **auth(app, tenant_urn="t", agent=agent),
            "x-agent": agent,
            "x-agent-key": first,
            "x-mcp-key": second,
        }
        response = client.get(url, headers=tool)
        assert response.status_code == 200, response.text
        assert response.json()["data"]["size_bytes"] == 5 and "storage_key" not in response.text
        assert client.post(upload, headers=tool, files={"file": ("two.txt", b"hello")}).status_code == 403
