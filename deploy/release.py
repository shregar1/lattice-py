"""Install immutable release bundles and switch a single systemd host atomically."""

import argparse
import fcntl
import os
import re
import subprocess
import time
import urllib.request
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from tempfile import mkdtemp

ROOT = Path("/srv/lattice")
MCP_ROOT = Path("/srv/lattice-mcp")
CONFIG = Path("/etc/lattice")
MCP_UNIT = "lattice-mcp.service"


def run(*args: str | Path) -> None:
    subprocess.run(args, check=True)


def require_host(stage: str, settings: str = "runtime.env") -> None:
    # Check the operator-owned file in this controller before invoking any
    # previous installation, whose own deployment code can be older.
    lines = (CONFIG / settings).read_text(encoding="utf-8").splitlines()
    declarations = [line.strip() for line in lines if re.match(r"\s*(?:export\s+)?LATTICE_STAGE\b", line)]
    if stage not in ("production", "staging") or declarations != [f"LATTICE_STAGE={stage}"]:
        raise ValueError("Host stage does not match the selected deployment")


def require_managed(root: Path, candidate: Path) -> None:
    marker = candidate / "lattice-release.sha256"
    if (
        candidate.parent != root
        or candidate.is_symlink()
        or not (candidate / "bin/python").is_file()
        or marker.is_symlink()
        or not marker.is_file()
        or not re.fullmatch("[a-f0-9]{64}", marker.read_text(encoding="ascii").strip())
    ):
        raise ValueError("Use a managed installation under the release root")


def install(bundle: Path, root: Path, digest: str | None = None, *, mcp: bool = False) -> Path:
    (wheel,) = bundle.glob("lattice_py-*.whl")
    locked = [bundle / "requirements.txt", bundle / "requirements-mcp.txt"]
    if not all(f.is_file() for f in locked):
        raise ValueError("Artifact checksum mismatch")
    requirements = locked[mcp]
    manifest = "".join(f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in (wheel, *locked))
    actual = sha256(manifest.encode()).hexdigest()
    if manifest != (bundle / "SHA256SUMS").read_text() or (digest is not None and actual != digest):
        raise ValueError("Artifact checksum mismatch")
    dest = Path(mkdtemp(prefix=actual[:16] + "-", dir=root))
    dest.chmod(0o755)
    python = dest / "bin/python"
    run("uv", "venv", "--no-managed-python", "--python", "3.13", dest)
    run(
        "uv",
        "pip",
        "install",
        "--python",
        python,
        "--require-hashes",
        "--only-binary",
        ":all:",
        "--no-deps",
        "-r",
        requirements,
    )
    run("uv", "pip", "install", "--python", python, "--no-deps", wheel)
    run("uv", "pip", "check", "--python", python)
    marker = dest / "lattice-release.sha256"
    marker.write_text(actual + "\n", encoding="ascii")
    marker.chmod(0o444)
    if mcp:
        run(python, "-I", "-c", "import mcp_server.__main__")
    else:
        run(python, "-I", "-m", "scripts.simulation", "--strict")
    return dest


def switch(link: Path, target: Path) -> None:
    temp = link.with_name(f".{link.name}.{os.getpid()}")
    temp.symlink_to(target, target_is_directory=True)
    os.replace(temp, link)


def verify(candidate: Path, stage: str, mode: str) -> None:
    options = ["--env-file", CONFIG / "runtime.env", "--stage", stage]
    if mode == "smoke":
        options.extend(["--staging-file", CONFIG / "smoke.env"])
    run(candidate / "bin/python", "-I", "-m", "scripts.verify_release", mode, *options)


def restart(candidate: Path, stage: str) -> None:
    run("systemctl", "restart", "lattice.service")
    verify(candidate, stage, "running")
    run("systemctl", "is-active", "--quiet", "lattice.service")


def activate(root: Path, candidate: Path, stage: str, check: Callable[[], None]) -> None:
    require_host(stage)
    current = root / "current"
    prior = current.resolve(strict=True) if current.is_symlink() else None
    require_managed(root, candidate)
    if prior:
        require_managed(root, prior)
    # Recheck immediately before switching, including on explicit rollback.
    verify(candidate, stage, "config")
    switch_over(root, candidate, prior, lambda installed: restart(installed, stage), "lattice.service", check)


def switch_over(
    root: Path,
    candidate: Path,
    prior: Path | None,
    start: Callable[[Path], None],
    unit: str,
    check: Callable[[], None] = lambda: None,
) -> None:
    current = root / "current"
    switch(current, candidate)
    try:
        start(candidate)
        check()
        if prior:
            switch(root / "previous", prior)
    except BaseException:
        if prior:
            switch(current, prior)
            start(prior)
        else:
            current.unlink()
            run("systemctl", "stop", unit)
        raise


def mcp_health_url() -> str:
    values = {"MCP_HOST": "127.0.0.1", "MCP_PORT": "8100"}
    for line in (CONFIG / "mcp.env").read_text(encoding="utf-8").splitlines():
        name, separator, value = line.strip().partition("=")
        if separator and name in values and value:
            values[name] = value
    if not re.fullmatch(r"[A-Za-z0-9.-]+", values["MCP_HOST"]) or not values["MCP_PORT"].isdecimal():
        raise ValueError("Use a plain MCP_HOST and MCP_PORT")
    return f"http://{values['MCP_HOST']}:{values['MCP_PORT']}/health"


def restart_mcp(_: Path) -> None:
    run("systemctl", "restart", MCP_UNIT)
    # The worker's own listener, without any proxy from the operator's environment.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    url = mcp_health_url()
    deadline = time.monotonic() + 60
    while True:
        try:
            with opener.open(url, timeout=4) as response:
                if response.status == 200:
                    break
        except OSError:
            pass
        if time.monotonic() >= deadline:
            raise RuntimeError("MCP worker failed its health check")
        time.sleep(1)
    run("systemctl", "is-active", "--quiet", MCP_UNIT)


def activate_mcp(root: Path, candidate: Path, stage: str) -> None:
    require_host(stage, "mcp.env")
    current = root / "current"
    prior = current.resolve(strict=True) if current.is_symlink() else None
    require_managed(root, candidate)
    if prior:
        require_managed(root, prior)
    switch_over(root, candidate, prior, restart_mcp, MCP_UNIT)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["install-test", "staging", "production", "rollback", "mcp", "rollback-mcp"]
    )
    parser.add_argument("bundle", type=Path, nargs="?")
    parser.add_argument("--test-root", type=Path)
    parser.add_argument(
        "--stage", choices=["staging", "production"], help="Required host stage for rollback and MCP actions"
    )
    parser.add_argument("--mcp", action="store_true", help="With install-test, install the MCP worker set")
    parser.add_argument("--digest", help="Expected SHA-256 of SHA256SUMS from the verified build")
    args = parser.parse_args()
    if args.action == "install-test":
        if not args.test_root or not args.bundle:
            parser.error("Specify a bundle and --test-root")
        args.test_root.mkdir(parents=True, exist_ok=True)
        print(install(args.bundle, args.test_root.resolve(), args.digest, mcp=args.mcp))
        return
    if args.action in ("rollback", "mcp", "rollback-mcp") and not args.stage:
        parser.error("Rollback and MCP actions require --stage")
    if not args.action.startswith("rollback") and (not args.bundle or not args.digest):
        parser.error("Specify the verified release directory and --digest")
    if args.action in ("mcp", "rollback-mcp"):
        with (MCP_ROOT / ".deploy.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require_host(args.stage, "mcp.env")
            if args.action == "mcp":
                candidate = install(args.bundle, MCP_ROOT, args.digest, mcp=True)
            else:
                candidate = (MCP_ROOT / "previous").resolve(strict=True)
            activate_mcp(MCP_ROOT, candidate, args.stage)
        return
    with (ROOT / ".deploy.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require_host(args.stage if args.action == "rollback" else args.action)
        if args.action == "rollback":
            activate(ROOT, (ROOT / "previous").resolve(strict=True), args.stage, lambda: None)
            return
        dest = install(args.bundle, ROOT, args.digest)
        verify(dest, args.action, "config")
        run(
            dest / "bin/python",
            "-I",
            "-m",
            "migrations",
            "--env-file",
            CONFIG / "migration.env",
            "--runtime-file",
            CONFIG / "runtime.env",
            "--stage",
            args.action,
        )
        verify(dest, args.action, "preflight")
        activate(
            ROOT,
            dest,
            args.action,
            lambda: verify(dest, "staging", "smoke") if args.action == "staging" else None,
        )


if __name__ == "__main__":
    main()
