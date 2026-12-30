"""Publish a systemd oneshot result for the Node Exporter textfile collector."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import time


def publish(directory: Path, timer: str, result: str) -> None:
    if timer not in {"backup", "reconcile", "prune"}:
        raise ValueError("Unknown timer")
    # Node Exporter can read the two numeric samples without access to the
    # backup or the service environment. It only collects complete .prom files.
    samples = (
        "# HELP lattice_timer_last_completion_timestamp_seconds Unix timestamp of the last completed run.\n"
        "# TYPE lattice_timer_last_completion_timestamp_seconds gauge\n"
        f'lattice_timer_last_completion_timestamp_seconds{{timer="{timer}"}} {int(time())}\n'
        "# HELP lattice_timer_success Whether the last completed run succeeded.\n"
        "# TYPE lattice_timer_success gauge\n"
        f'lattice_timer_success{{timer="{timer}"}} {int(result == "success")}\n'
    )
    with NamedTemporaryFile(dir=directory, mode="w", encoding="ascii", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(samples)
            stream.flush()
            temporary.chmod(0o644)
            temporary.replace(directory / f"lattice_{timer}.prom")
        finally:
            temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timer", choices=("backup", "reconcile", "prune"))
    args = parser.parse_args()
    publish(Path(os.environ["STATE_DIRECTORY"]), args.timer, os.environ["SERVICE_RESULT"])


if __name__ == "__main__":
    main()
