"""Test deployment behavior.

Run these cases with python -m pytest tests/test_deployment.py.

Class:
    None.

Method:
    candidate(root, name) (Any): Return candidate.
    staging_host(tmp_path, monkeypatch) (None): Process staging host.
    test_activation_failure_restores_last_release(tmp_path, monkeypatch, stage, staging_host) (None): Verify that activation failure restores last release.
    test_checksum_mismatch_never_installs(tmp_path, monkeypatch) (None): Verify that checksum mismatch never installs.
    test_production_preflight_requires_explicit_settings(monkeypatch) (None): Verify that production preflight requires explicit settings.
    test_staging_checks_refuse_live_host_or_plaintext(monkeypatch) (None): Verify that staging checks refuse live host or plaintext.
    test_bad_readback_still_cleans_up_temporary_object() (None): Verify that bad readback still cleans up temporary object.
    test_release_rejects_self_consistent_bundle_with_wrong_external_digest(tmp_path, monkeypatch) (None): Verify that release rejects self consistent bundle with wrong external digest.
    test_rollback_refuses_stage_mismatch_before_switch(tmp_path, monkeypatch, staging_host) (None): Verify that rollback refuses stage mismatch before switch.
    test_bundle_without_the_mcp_requirements_never_installs(tmp_path, monkeypatch) (None): Verify that bundle without the mcp requirements never installs.
    test_mcp_activation_checks_stage_and_restores_last_release(tmp_path, monkeypatch, healthy) (None): Verify that mcp activation checks stage and restores last release.
    test_mcp_service_runs_the_managed_release() (None): Verify that mcp service runs the managed release.
    test_running_service_must_be_active_after_check(tmp_path, monkeypatch) (None): Verify that running service must be active after check.
    test_ready_exposes_boot_identity_only_to_authorized_checks(monkeypatch, tmp_path) (None): Verify that ready exposes boot identity only to authorized checks.
    test_missing_identity_stops_staging_before_credentials_or_writes(monkeypatch, tmp_path) (None): Verify that missing identity stops staging before credentials or writes.
    test_running_checks_loopback_and_prefixed_ingress_without_proxy_or_redirects(monkeypatch) (None): Verify that running checks loopback and prefixed ingress without proxy or redirects.
    test_release_rejects_missing_protections(monkeypatch, policy, cache) (None): Verify that release rejects missing protections.
    test_proxy_sets_one_transport_policy_even_on_errors() (None): Verify that proxy sets one transport policy even on errors.

Var:
    None.

Example:
    None.
"""

import httpx
import pytest
from hashlib import sha256
from pathlib import Path
from unittest.mock import AsyncMock, Mock

from configurations.runtime import Settings
from deploy import release
from scripts import verify_release
from scripts.verify_release import production_settings, staging_url, storage_roundtrip
from utilities.hmac import DeviceHMAC


def candidate(root: Path, name: str):
    """Return candidate.

    Args:
        root (Path): Base directory for related files.
        name (str): Name that identifies the requested item.

    Returns:
        Any: Destination returned to the caller.

    Raises:
        None.
    """
    destination = root / name
    (destination / "bin").mkdir(parents=True)
    (destination / "bin/python").touch()
    (destination / "lattice-release.sha256").write_text("a" * 64)
    return destination


@pytest.fixture
def staging_host(tmp_path, monkeypatch):
    """Process staging host.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setattr(release, "CONFIG", tmp_path)
    (tmp_path / "runtime.env").write_text("LATTICE_STAGE=staging\n")


@pytest.mark.parametrize("stage", ["restart", "smoke", "success"])
def test_activation_failure_restores_last_release(tmp_path, monkeypatch, stage, staging_host):
    """Verify that activation failure restores last release.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.
        stage (Callable): Decorator that records start, completion and failure events.
        staging_host (Any): Test fixture for staging host.

    Returns:
        None.

    Raises:
        None.
    """
    old = candidate(tmp_path, "old")
    new = candidate(tmp_path, "new")
    current = tmp_path / "current"
    current.symlink_to(old)
    events = []

    def restart(installed, target_stage):
        """Process restart.

        Args:
            installed (Any): Installed.
            target_stage (Any): Target stage.

        Returns:
            None.

        Raises:
            RuntimeError: Unavailable.
        """
        assert installed == current.resolve() and target_stage == "staging"
        events.append(current.resolve())
        if stage == "restart" and current.resolve() == new:
            raise RuntimeError("unavailable")

    def smoke():
        """Process smoke.

        Args:
            None.

        Returns:
            None.

        Raises:
            RuntimeError: Bad release.
        """
        if stage == "smoke":
            raise RuntimeError("bad release")

    monkeypatch.setattr(release, "verify", Mock())
    monkeypatch.setattr(release, "restart", restart)
    if stage == "success":
        release.activate(tmp_path, new, "staging", smoke)
        assert current.resolve() == new and (tmp_path / "previous").resolve() == old
        release.activate(tmp_path, (tmp_path / "previous").resolve(), "staging", lambda: None)
    else:
        with pytest.raises(RuntimeError):
            release.activate(tmp_path, new, "staging", smoke)
    assert events == [new, old]
    assert current.resolve() == old


def test_checksum_mismatch_never_installs(tmp_path, monkeypatch):
    """Verify that checksum mismatch never installs.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    installer = Mock()
    monkeypatch.setattr(release, "run", installer)
    for file in ["lattice_py-0.1-py3-none-any.whl", "SHA256SUMS", "requirements.txt", "requirements-mcp.txt"]:
        (tmp_path / file).write_text("wrong")
    with pytest.raises(ValueError, match="checksum"):
        release.install(tmp_path, tmp_path)
    installer.assert_not_called()


def test_production_preflight_requires_explicit_settings(monkeypatch):
    """Verify that production preflight requires explicit settings.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("LATTICE_ENV", "development")
    with pytest.raises(RuntimeError, match="production"):
        production_settings()
    for key, value in {
        "LATTICE_ENV": "production",
        "LATTICE_STAGE": "production",
        "DATABASE_URL": "postgresql://unused/test",
        "STORAGE_BUCKET": "test",
        "JWT_SECRET": "a" * 40,
        "JWT_REFRESH_SECRET": "b" * 40,
        "METRICS_TOKEN": "c" * 40,
        "RATE_LIMIT_REDIS_URL": "redis://unused",
        "DOCUMENT_SCAN_POLICY": "required",
        "STORAGE_PUBLIC_BASE_URL": "",
        "R2_PUBLIC_BASE_URL": "",
        "CLAMD_SOCKET": "",
    }.items():
        monkeypatch.setenv(key, value)
    with pytest.raises(ValueError, match="CLAMD_SOCKET"):
        production_settings()
    monkeypatch.setenv("CLAMD_SOCKET", "/run/clamd")
    assert production_settings().scanner_socket == Path("/run/clamd")


def test_staging_checks_refuse_live_host_or_plaintext(monkeypatch):
    """Verify that staging checks refuse live host or plaintext.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("LATTICE_STAGE", "production")
    with pytest.raises(RuntimeError, match="staging"):
        staging_url()
    monkeypatch.setenv("LATTICE_STAGE", "staging")
    monkeypatch.setenv("LATTICE_INGRESS_URL", "http://staging.example.test")
    with pytest.raises(RuntimeError, match="HTTPS"):
        staging_url()
    monkeypatch.setenv("LATTICE_INGRESS_URL", "https://staging.example.test/prefix/")
    monkeypatch.delenv("STAGING_BASE_URL", raising=False)
    assert staging_url() == "https://staging.example.test/prefix"
    monkeypatch.setenv("STAGING_BASE_URL", "https://wrong.example.test/prefix")
    with pytest.raises(RuntimeError, match="match"):
        staging_url()


@pytest.mark.asyncio
async def test_bad_readback_still_cleans_up_temporary_object():
    """Verify that bad readback still cleans up temporary object.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    storage = AsyncMock()
    storage.download_bytes.return_value = b"invalid"
    with pytest.raises(RuntimeError, match="mismatch"):
        await storage_roundtrip(storage)
    key = storage.upload_bytes.await_args.args[0]
    assert key.startswith("_lattice_checks/")
    storage.delete_object.assert_awaited_once_with(key)


def test_release_rejects_self_consistent_bundle_with_wrong_external_digest(tmp_path, monkeypatch):
    """Verify that release rejects self consistent bundle with wrong external digest.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    installer = Mock()
    monkeypatch.setattr(release, "run", installer)
    files = ["lattice_py-0.1-py3-none-any.whl", "requirements.txt", "requirements-mcp.txt"]
    for file in files:
        (tmp_path / file).write_bytes(b"example")
    manifest = "".join(f"{sha256(b'example').hexdigest()}  {name}\n" for name in files)
    (tmp_path / "SHA256SUMS").write_text(manifest)
    with pytest.raises(ValueError, match="checksum"):
        release.install(tmp_path, tmp_path, "0" * 64)
    installer.assert_not_called()


def test_rollback_refuses_stage_mismatch_before_switch(tmp_path, monkeypatch, staging_host):
    """Verify that rollback refuses stage mismatch before switch.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.
        staging_host (Any): Test fixture for staging host.

    Returns:
        None.

    Raises:
        None.
    """
    old = candidate(tmp_path, "old")
    new = candidate(tmp_path, "new")
    current = tmp_path / "current"
    current.symlink_to(new)
    verify = Mock()
    monkeypatch.setattr(release, "verify", verify)
    restart = Mock()
    monkeypatch.setattr(release, "restart", restart)
    with pytest.raises(ValueError, match="Host stage"):
        release.activate(tmp_path, old, "production", lambda: None)
    verify.assert_not_called()
    (old / "lattice-release.sha256").unlink()
    with pytest.raises(ValueError, match="managed"):
        release.activate(tmp_path, old, "staging", lambda: None)
    verify.assert_not_called()
    restart.assert_not_called()
    assert current.resolve() == new


def test_bundle_without_the_mcp_requirements_never_installs(tmp_path, monkeypatch):
    """Verify that bundle without the mcp requirements never installs.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    installer = Mock()
    monkeypatch.setattr(release, "run", installer)
    files = ["lattice_py-0.1-py3-none-any.whl", "requirements.txt"]
    for file in files:
        (tmp_path / file).write_bytes(b"example")
    (tmp_path / "SHA256SUMS").write_text(
        "".join(f"{sha256(b'example').hexdigest()}  {name}\n" for name in files)
    )
    with pytest.raises(ValueError, match="checksum"):
        release.install(tmp_path, tmp_path)
    installer.assert_not_called()


@pytest.mark.parametrize("healthy", [True, False])
def test_mcp_activation_checks_stage_and_restores_last_release(tmp_path, monkeypatch, healthy):
    """Verify that mcp activation checks stage and restores last release.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.
        healthy (Any): Test fixture for healthy.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setattr(release, "CONFIG", tmp_path)
    (tmp_path / "mcp.env").write_text("LATTICE_STAGE=staging\nMCP_PORT=8123\n")
    assert release.mcp_health_url() == "http://127.0.0.1:8123/health"
    old = candidate(tmp_path, "old")
    new = candidate(tmp_path, "new")
    current = tmp_path / "current"
    current.symlink_to(old)
    started = []

    def start(installed):
        """Start test deployment.

        Args:
            installed (Any): Installed.

        Returns:
            None.

        Raises:
            RuntimeError: MCP worker failed its health check.
        """
        assert installed == current.resolve()
        started.append(installed)
        if not healthy and installed == new:
            raise RuntimeError("MCP worker failed its health check")

    monkeypatch.setattr(release, "restart_mcp", start)
    with pytest.raises(ValueError, match="Host stage"):
        release.activate_mcp(tmp_path, new, "production")
    assert started == [] and current.resolve() == old
    if healthy:
        release.activate_mcp(tmp_path, new, "staging")
        assert started == [new]
        assert current.resolve() == new and (tmp_path / "previous").resolve() == old
    else:
        with pytest.raises(RuntimeError, match="health"):
            release.activate_mcp(tmp_path, new, "staging")
        assert started == [new, old] and current.resolve() == old


def test_mcp_service_runs_the_managed_release():
    """Verify that mcp service runs the managed release.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    unit = (Path(__file__).resolve().parents[1] / "deploy" / "lattice-mcp.service").read_text()
    assert "ExecStart=/srv/lattice-mcp/current/bin/python -I -m mcp_server\n" in unit
    assert "EnvironmentFile=/etc/lattice/mcp.env\n" in unit and "User=lattice-mcp\n" in unit


def test_running_service_must_be_active_after_check(tmp_path, monkeypatch):
    """Verify that running service must be active after check.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    run = Mock()
    verify = Mock()
    monkeypatch.setattr(release, "run", run)
    monkeypatch.setattr(release, "verify", verify)
    release.restart(tmp_path, "production")
    verify.assert_called_once_with(tmp_path, "production", "running")
    assert run.call_args.args == ("systemctl", "is-active", "--quiet", "lattice.service")


@pytest.mark.asyncio
async def test_ready_exposes_boot_identity_only_to_authorized_checks(monkeypatch, tmp_path):
    """Verify that ready exposes boot identity only to authorized checks.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    settings = Settings(metrics_token="m" * 40, local_directory=tmp_path)
    monkeypatch.setattr(verify_release, "production_settings", lambda: settings)
    monkeypatch.setattr(verify_release, "installed_digest", lambda: "a" * 64)
    monkeypatch.setenv("LATTICE_STAGE", "staging")
    app = verify_release.production_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"},
            transport=httpx.ASGITransport(app=app),
            base_url="http://localhost",
        ) as client,
    ):
        for token in ("", "wrong"):
            response = await client.get("/ready", headers=verify_release.bearer(token))
            assert response.status_code == 200
            assert "x-lattice-stage" not in response.headers and "x-lattice-release" not in response.headers
        await verify_release.verify_identity(client, settings)
        monkeypatch.setenv("LATTICE_STAGE", "production")
        with pytest.raises(RuntimeError, match="digest"):
            await verify_release.verify_identity(client, settings)
        monkeypatch.setenv("LATTICE_STAGE", "staging")
        monkeypatch.setattr(verify_release, "installed_digest", lambda: "b" * 64)
        with pytest.raises(RuntimeError, match="digest"):
            await verify_release.verify_identity(client, settings)


@pytest.mark.asyncio
async def test_missing_identity_stops_staging_before_credentials_or_writes(monkeypatch, tmp_path):
    """Verify that missing identity stops staging before credentials or writes.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        tmp_path (Any): Temporary directory isolated to this test.

    Returns:
        None.

    Raises:
        None.
    """
    settings = Settings(metrics_token="m" * 40, local_directory=tmp_path)
    monkeypatch.setenv("LATTICE_STAGE", "staging")
    monkeypatch.setenv("LATTICE_INGRESS_URL", "https://ingress.example.test/app")
    monkeypatch.delenv("STAGING_BASE_URL", raising=False)
    monkeypatch.setenv("STAGING_ADMIN_TOKEN", "administrator")
    monkeypatch.setenv("STAGING_USER_TOKEN", "regular-user")
    monkeypatch.setattr(verify_release, "installed_digest", lambda: "a" * 64)
    requests = []

    def handler(request):
        """Return handler.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Response: Handler result.

        Raises:
            None.
        """
        requests.append(request)
        return httpx.Response(200, json={"status": "ready"})

    client = httpx.AsyncClient
    monkeypatch.setattr(
        verify_release.httpx,
        "AsyncClient",
        lambda **kwargs: client(transport=httpx.MockTransport(handler), **kwargs),
    )
    with pytest.raises(RuntimeError, match="digest"):
        await verify_release.staging(settings)
    assert [(r.method, r.url.path) for r in requests] == [("GET", "/app/ready")]
    assert requests[0].headers["authorization"] == f"Bearer {settings.metrics_token}"
    for load, concurrency in [(81, 1), (8, 5), (2, 0)]:
        with pytest.raises(ValueError):
            await verify_release.staging(settings, load=load, concurrency=concurrency)
    assert len(requests) == 1


@pytest.mark.asyncio
async def test_running_checks_loopback_and_prefixed_ingress_without_proxy_or_redirects(monkeypatch):
    """Verify that running checks loopback and prefixed ingress without proxy or redirects.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    requests = []
    settings = Settings(metrics_token="m" * 40)
    monkeypatch.setenv("LATTICE_STAGE", "production")
    monkeypatch.setenv("LATTICE_INGRESS_URL", "https://ingress.example.test/api")
    monkeypatch.setattr(verify_release, "installed_digest", lambda: "d" * 64)

    def handler(request):
        """Return handler.

        Args:
            request (Request): Incoming request and its scoped state.

        Returns:
            Response: Handler result.

        Raises:
            None.
        """
        requests.append(str(request.url))
        return httpx.Response(
            200,
            headers={
                "X-Lattice-Stage": "production",
                "X-Lattice-Release": "d" * 64,
                "Cache-Control": "private, no-store",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            },
        )

    client = httpx.AsyncClient

    def local_client(**kwargs):
        """Return local client.

        Args:
            kwargs (dict): Additional keyword arguments.

        Returns:
            Any: Local client result.

        Raises:
            None.
        """
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(verify_release.httpx, "AsyncClient", local_client)
    await verify_release.running(settings)
    assert requests == ["http://127.0.0.1:8000/ready", "https://ingress.example.test/api/ready"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "policy, cache",
    [
        ("", "no-store"),
        ("max-age=0", "no-store"),
        ("max-age=31536000; includeSubDomains", "private"),
        ("max-age=31536000; includeSubDomains", "x-no-store"),
    ],
)
async def test_release_rejects_missing_protections(monkeypatch, policy, cache):
    """Verify that release rejects missing protections.

    Args:
        monkeypatch (Any): Fixture that restores patched state after the test.
        policy (Any): Test fixture for policy.
        cache (Any): Previously resolved values available for reuse.

    Returns:
        None.

    Raises:
        None.
    """
    monkeypatch.setenv("LATTICE_STAGE", "production")
    monkeypatch.setattr(verify_release, "installed_digest", lambda: "d" * 64)
    headers = {
        "X-Lattice-Stage": "production",
        "X-Lattice-Release": "d" * 64,
        "Cache-Control": cache,
        "Strict-Transport-Security": policy,
    }
    transport = httpx.MockTransport(lambda request: httpx.Response(200, headers=headers))
    async with httpx.AsyncClient(transport=transport, base_url="https://ingress.example.test") as client:
        with pytest.raises(RuntimeError, match="no-store|HSTS"):
            await verify_release.verify_identity(client, Settings(metrics_token="m" * 40))


def test_proxy_sets_one_transport_policy_even_on_errors():
    """Verify that proxy sets one transport policy even on errors.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    from constants.middleware import MiddlewareHeader

    proxy = (Path(__file__).resolve().parents[1] / "deploy" / "nginx.conf").read_text()
    _, policy = MiddlewareHeader.STRICT_TRANSPORT_SECURITY
    assert "proxy_hide_header Strict-Transport-Security;" in proxy
    assert f'add_header Strict-Transport-Security "{policy}" always;' in proxy
