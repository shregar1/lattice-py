"""Test monitoring behavior.

Run these cases with python -m pytest tests/test_monitoring.py.

Class:
    None.

Method:
    test_only_completed_readiness_checks_advance_heartbeat(tmp_path, monkeypatch) (None): Verify that only completed readiness checks advance heartbeat.
    test_timer_service_reports_outcome_and_recovers(tmp_path, monkeypatch, timer) (None): Verify that timer service reports outcome and recovers.
    test_failed_timer_metric_publication_preserves_previous_snapshot(tmp_path, monkeypatch) (None): Verify that failed timer metric publication preserves previous snapshot.

Var:
    None.

Example:
    None.
"""

import asyncio
import httpx
import pytest
from pathlib import Path
from unittest.mock import AsyncMock

from app import Application
from configurations.runtime import Settings
from scripts import timer_metrics
from utilities.hmac import DeviceHMAC


@pytest.mark.asyncio
async def test_only_completed_readiness_checks_advance_heartbeat(tmp_path, monkeypatch):
    """Verify that only completed readiness checks advance heartbeat.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    now = 100
    monkeypatch.setattr("controllers.health.routes.time", lambda: now)
    token = "m" * 40
    storage = AsyncMock()
    storage.ready.side_effect = [False, True]
    settings = Settings(local_directory=tmp_path, metrics_token=token)
    app = Application(settings, storage=storage, records=storage)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            headers={"X-Device-Fingerprint": DeviceHMAC.from_env().issue(), "X-Reference-ID": "test"},
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as client,
    ):

        async def heartbeat():
            """Return heartbeat.

            Args:
                None.

            Returns:
                int: Heartbeat result.

            Raises:
                None.
            """
            result = await client.get("/metrics", headers={"Authorization": f"Bearer {token}"})
            assert result.status_code == 200
            metric = "lattice_readiness_last_check_timestamp_seconds "
            return int(
                next(
                    line.removeprefix(metric) for line in result.text.splitlines() if line.startswith(metric)
                )
            )

        assert (await client.get("/health")).status_code == 200
        assert await heartbeat() == 0
        assert (await client.get("/ready")).status_code == 503
        assert await heartbeat() == 100
        now = 120
        assert (await client.get("/ready")).status_code == 200
        assert await heartbeat() == 120
        now = 140
        entered = asyncio.Event()

        async def blocked():
            """Process blocked.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """
            entered.set()
            await asyncio.Event().wait()

        storage.ready.side_effect = blocked
        probe = asyncio.create_task(client.get("/ready"))
        await asyncio.wait_for(entered.wait(), 1)
        probe.cancel()
        with pytest.raises(asyncio.CancelledError):
            await probe
        assert await heartbeat() == 120


@pytest.mark.parametrize("timer", ["backup", "reconcile", "prune"])
def test_timer_service_reports_outcome_and_recovers(tmp_path, monkeypatch, timer):
    """Verify that timer service reports outcome and recovers.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.
        timer (Any): Test fixture for timer.

    Returns:
        None.

    Raises:
        None.
    """
    service = Path(__file__).resolve().parents[1] / "deploy" / f"lattice-{timer}.service"
    config = service.read_text()
    assert f"StateDirectory=lattice-metrics/{timer}\n" in config
    assert f"ExecStopPost=/srv/lattice/current/bin/python -I -m scripts.timer_metrics {timer}\n" in config
    monkeypatch.setenv("STATE_DIRECTORY", str(tmp_path))
    monkeypatch.setattr("sys.argv", ["timer_metrics", timer])
    monkeypatch.setattr(timer_metrics, "time", lambda: now)
    path = tmp_path / f"lattice_{timer}.prom"
    for now, result, success in [
        (100, "success", 1),
        (110, "exit-code", 0),
        (120, "timeout", 0),
        (130, "success", 1),
    ]:
        monkeypatch.setenv("SERVICE_RESULT", result)
        timer_metrics.main()
        assert list(tmp_path.iterdir()) == [path]
        assert path.stat().st_mode & 0o777 == 0o644
        samples = [line for line in path.read_text().splitlines() if not line.startswith("#")]
        assert samples == [
            f'lattice_timer_last_completion_timestamp_seconds{{timer="{timer}"}} {now}',
            f'lattice_timer_success{{timer="{timer}"}} {success}',
        ]


def test_failed_timer_metric_publication_preserves_previous_snapshot(tmp_path, monkeypatch):
    """Verify that failed timer metric publication preserves previous snapshot.

    Args:
        tmp_path (Any): Temporary directory isolated to this test.
        monkeypatch (Any): Fixture that restores patched state after the test.

    Returns:
        None.

    Raises:
        None.
    """
    timer_metrics.publish(tmp_path, "backup", "success")
    path = tmp_path / "lattice_backup.prom"
    previous = path.read_bytes()

    def fail_replace(*args):
        """Process fail replace.

        Args:
            args (tuple): Additional positional arguments.

        Returns:
            None.

        Raises:
            OSError: Unavailable.
        """
        raise OSError("unavailable")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(OSError, match="unavailable"):
        timer_metrics.publish(tmp_path, "backup", "timeout")
    assert list(tmp_path.iterdir()) == [path]
    assert path.read_bytes() == previous
