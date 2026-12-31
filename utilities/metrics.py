"""Per-worker counters with a bounded metric vocabulary and no request identifiers.

Import increment, observe, exposition from utilities.metrics.

Class:
    None.

Method:
    increment(name, amount=1) (None): Increment metrics.
    observe(status, elapsed) (None): Process observe.
    exposition(state) (str): Return exposition.

Var:
    None.

Example:
    >>> from utilities.metrics import increment
    >>> from inspect import signature
    >>> 'name' in signature(increment).parameters
    True
"""

from collections import Counter
from datetime import UTC, datetime
from threading import Lock
from typing import Any

from prometheus_client import generate_latest

from utilities.performance.runtime import REGISTRY

_LOCK = Lock()
_COUNTERS = Counter(
    dict.fromkeys(
        (
            "upload_uncertain_commits",
            "upload_claim_release_failures",
            "upload_cleanup_failures",
            "upload_concurrency_rejections",
            "http_concurrency_rejections",
            "connection_rejections",
            "blacklist_refresh_failures",
            "blacklist_stale",
            "rate_limit_fallbacks",
            "rate_limit_rejections",
            "scanner_rejections",
            "scanner_failures",
            "readiness_failures",
            "storage_probe_failures",
            "transaction_log_drops",
            "staff_access_log_failures",
            "http_2xx",
            "http_3xx",
            "http_4xx",
            "http_5xx",
        ),
        0,
    )
)
_BUCKETS = (0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 30)
_observations = Counter()
_duration = 0.0


def increment(name: str, amount: int = 1) -> None:
    """Increment metrics.

    Args:
        name (str): Name that identifies the requested item.
        amount (int): Amount.

    Returns:
        None.

    Raises:
        None.
    """
    with _LOCK:
        _COUNTERS[name] += amount


def observe(status: int, elapsed: float) -> None:
    """Process observe.

    Args:
        status (int): Outcome or current state of the operation.
        elapsed (float): Elapsed.

    Returns:
        None.

    Raises:
        None.
    """
    global _duration
    with _LOCK:
        _COUNTERS[f"http_{status // 100}xx"] += 1
        _duration += elapsed
        _observations["+Inf"] += 1
        for bound in _BUCKETS:
            if elapsed <= bound:
                _observations[bound] += 1


def exposition(state: Any) -> str:
    """Return exposition.

    Args:
        state (Any): Resources attached to the application instance.

    Returns:
        str: Exposition result.

    Raises:
        None.
    """
    lines = []
    with _LOCK:
        for name, value in sorted(_COUNTERS.items()):
            lines.extend((f"# TYPE lattice_{name}_total counter", f"lattice_{name}_total {value}"))
        base = "lattice_http_request_duration_seconds"
        lines.append(f"# TYPE {base} histogram")
        for upper in (*_BUCKETS, "+Inf"):
            lines.append(f'{base}_bucket{{le="{upper}"}} {_observations[upper]}')
        lines.extend((f"{base}_sum {_duration}", f"{base}_count {_observations['+Inf']}"))
    loaded = state.blacklist.loaded_at
    gauges = {
        "readiness_last_check_timestamp_seconds": state.last_readiness_check,
        "blacklist_age_seconds": (datetime.now(UTC) - loaded).total_seconds() if loaded else 0,
        "blacklist_ready": int(state.blacklist.ready),
    }
    if state.database is not None:
        pool = state.database.engine.pool
        gauges["postgres_connections_in_use"] = pool.checkedout()
        gauges["postgres_connection_limit"] = state.database.pool_size + state.database.max_overflow
    for name, value in gauges.items():
        lines.extend((f"# TYPE lattice_{name} gauge", f"lattice_{name} {value}"))
    return "\n".join(lines) + "\n" + generate_latest(REGISTRY).decode("utf-8")
