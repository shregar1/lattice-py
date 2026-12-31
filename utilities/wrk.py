"""Run a native wrk benchmark against a local read-only HTTP endpoint.

Run python -m utilities.wrk --help from the repository root.

Class:
    WrkUtility: Validate the endpoint and run a bounded series of local GET benchmarks.

Method:
    main() (int): Parse the command and return the benchmark exit status.

Var:
    PATHS (tuple): Supported local routes.
    DEVICE_ENV (str): Issued fingerprint variable.

Example:
    >>> from utilities.wrk import WrkUtility
    >>> callable(WrkUtility.run)
    True
"""

import argparse
import gzip
import http.client
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
from contextlib import closing, contextmanager, nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

from utilities.abstraction import IUtility
from utilities.hmac import DEVICE_PATTERN, DeviceHMAC, KEY_ENV
from utilities.wrk_metrics import ENCODINGS, LUA, PAYLOAD, benchmark_body, check_results

PATHS = ("/health", "/ready")
DEVICE_ENV = "LATTICE_DEVICE_FINGERPRINT"


class WrkUtility(IUtility):
    """Run local GET benchmarks without exposing credentials in command arguments.

    Attributes:
        None.

    Methods:
        run(options) (int): Preflight a local route and run each requested concurrency level.

    Example:
        >>> from utilities.wrk import WrkUtility
        >>> callable(WrkUtility.run)
        True
    """

    @staticmethod
    def _credentials(path):
        """Prepare credentials for the selected route.

        Args:
            path (str): Local request path.

        Returns:
            dict: Only the credentials required by the wrk child process.

        Raises:
            ValueError: The issued device credential is missing or malformed.
        """
        device = os.environ.get(DEVICE_ENV)
        if not device and os.environ.get(KEY_ENV):
            device = DeviceHMAC.from_env().issue()
        if not device or not re.fullmatch(DEVICE_PATTERN, device):
            raise ValueError(f"Set {DEVICE_ENV} to a fingerprint issued by this server")
        return {"WRK_DEVICE": device}

    @staticmethod
    def _verify_payload(response, encoding):
        """Check the actual wire representation against the fixed synthetic JSON bytes.

        Args:
            response (HTTPResponse): Response from our isolated worker.
            encoding (str): Expected encoding selected by the benchmark.

        Returns:
            bytes: Decoded JSON identical to the known body.

        Raises:
            ValueError: Unsupported, mismatched or corrupted representation.
        """
        actual = response.getheader("Content-Encoding", "identity").lower()
        if actual != encoding:
            raise ValueError(
                f"Expected {encoding}, received {actual}. Check HTTP_COMPRESSION and codec support."
            )
        expected = benchmark_body()
        body = response.read(len(expected) * 2)
        try:
            if encoding == "gzip":
                decoded = gzip.decompress(body)
            elif encoding == "br":
                import brotli

                decoded = brotli.decompress(body)
            elif encoding == "zstd":
                try:
                    from compression import zstd
                except ImportError:
                    import zstandard

                    decoded = zstandard.ZstdDecompressor().decompress(body, max_output_size=len(expected))
                else:
                    decoded = zstd.decompress(body)
            else:
                decoded = body
        except ImportError as error:
            raise ValueError(f"Missing client decoder for {encoding}") from error
        except Exception as error:
            raise ValueError(f"Invalid {encoding} representation") from error
        if decoded != expected:
            raise ValueError("Decoded benchmark payload changed")
        if encoding != "identity" and len(body) >= len(expected):
            raise ValueError("Compression did not reduce the synthetic JSON body")
        print(
            f"Verified encoding={actual} raw_bytes={len(decoded)} wire_body_bytes={len(body)} "
            f"savings={1 - len(body) / len(decoded):.1%}",
            flush=True,
        )
        return decoded

    @staticmethod
    def _preflight(port, path, credentials):
        """Confirm the local server accepts and echoes a request reference before sending load.

        Args:
            port (int): Local TCP port.
            path (str): Read-only route.
            credentials (dict): Issued device credential.

        Returns:
            object: Decoded data for comparison after the run.

        Raises:
            ValueError: The endpoint rejected the probe or returned unrelated headers.
        """
        ref = secrets.token_hex(16)
        headers = {"X-Reference-ID": ref, "X-Device-Fingerprint": credentials["WRK_DEVICE"]}
        if "WRK_BEARER" in credentials:
            headers["Authorization"] = "Bearer " + credentials["WRK_BEARER"]
        headers["Accept-Encoding"] = credentials.get("WRK_ENCODING", "identity")
        with closing(http.client.HTTPConnection("127.0.0.1", port, timeout=10)) as client:
            client.request("GET", path, headers=headers)
            response = client.getresponse()
            if response.status != 200 or response.getheader("X-Reference-ID") != ref:
                raise ValueError(
                    f"Local preflight failed (HTTP {response.status}). Check route and credentials."
                )

            if path == PAYLOAD:
                return WrkUtility._verify_payload(response, credentials["WRK_ENCODING"])
            payload = json.loads(response.read())
            if not payload or not isinstance(payload, dict):
                raise ValueError("Expected an object from the read endpoint")
            return payload.get("data", payload)

    @classmethod
    @contextmanager
    def _isolated(cls, folder, n, policy, path, encoding="identity"):
        """Reserve a private endpoint and start one worker with disposable credentials.

        Args:
            folder (Path): Temporary data directory.
            n (int): Native connection count.
            policy (bool): Keep the normal socket and request budgets.
            path (str): Read-only route to probe once the worker starts.
            encoding (str): HTTP content encoding requested by the isolated client.

        Returns:
            Iterator: Bound port, temporary credentials and the initial response data.

        Raises:
            ValueError: The application exits before listening or fails to start in time.
        """
        key = secrets.token_hex(32)
        env = {
            "PATH": os.defpath,
            "HOME": os.environ.get("HOME", str(folder)),
            "TMPDIR": str(folder),
            KEY_ENV: key,
        }
        credentials = {"WRK_DEVICE": DeviceHMAC(bytes.fromhex(key)).issue()}

        for name in ("HTTP_COMPRESSION", "HTTP_COMPRESSION_MIN_BYTES"):
            if name in os.environ:
                env[name] = os.environ[name]
        if path == PAYLOAD:
            env["WRK_PAYLOAD"] = "1"
            credentials["WRK_ENCODING"] = encoding
            if encoding != "identity":
                env.setdefault("HTTP_COMPRESSION", encoding)
            from constants.layer.utility import Utility
            from dependencies.utility import UtilityDependency

            env["WRK_JWT_SECRET"] = secrets.token_hex(32)
            signer = UtilityDependency(Utility.JWT).resolve(
                secret=env["WRK_JWT_SECRET"],
                refresh_secret=secrets.token_hex(32),
                issuer="lattice",
                audience="lattice-api",
            )
            credentials["WRK_BEARER"] = signer.create_access_token(
                "benchmark", user_type_code="USER", tenant_urn="isolated"
            )
        sockets = 512 if policy else max(512, n + 64)
        profile = "policy" if policy else "capacity"
        quota = "1000000/min" if path == PAYLOAD else "exempt"
        print(f"Isolated {profile} active=64 sockets={sockets} route_quota={quota}", flush=True)
        # Retain ownership of the address, including during startup and shutdown.
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
            fd = listener.fileno()
            command = [sys.executable, "-B", "-m", "scripts.wrk_server", str(fd), str(sockets), profile]
            with subprocess.Popen(command, pass_fds=(fd,), env=env) as child:
                try:
                    # SO_ACCEPTCONN can raise ENOPROTOOPT on macOS. Use the
                    # authenticated preflight itself, keeping its data for recovery.
                    deadline = time.monotonic() + 120
                    while True:
                        code = child.poll()
                        if code is not None:
                            raise ValueError(f"Isolated server failed to start (exit {code})")
                        if time.monotonic() >= deadline:
                            raise ValueError("Isolated server did not start listening within 120s")
                        try:
                            expected = cls._preflight(port, path, credentials)
                            break
                        except ConnectionRefusedError:
                            # The child owns the bound socket but has not called listen yet.
                            time.sleep(0.05)
                    yield port, credentials, expected
                finally:
                    if child.poll() is None:
                        child.terminate()
                        try:
                            child.wait(timeout=15)
                        except subprocess.TimeoutExpired:
                            child.kill()
                            child.wait()
                            raise ValueError("Isolated server did not shut down within 15s") from None

    @classmethod
    def _recover(cls, port, path, credentials, expected):
        """Confirm that the server can complete a fresh read after pressure stops.

        Args:
            port (int): Target port.
            path (str): Read-only route.
            credentials (dict): Ephemeral device and optional reader credential.
            expected (object): Stable result of the preflight, if applicable.

        Returns:
            None.

        Raises:
            ValueError: The application did not recover or a stable response changed.
        """
        started = time.monotonic()
        while True:
            try:
                result = cls._preflight(port, path, credentials)
            except (OSError, http.client.HTTPException, ValueError) as error:
                if time.monotonic() - started >= 10 or (
                    isinstance(error, ValueError) and "HTTP 503" not in str(error)
                ):
                    raise ValueError(f"Recovery failed on {path}: {error}") from error
                time.sleep(1)
                continue
            if expected is not None and result != expected:
                raise ValueError(f"Recovery failed on {path}: data changed during read-only load")
            print(f"Recovery GET {path} OK elapsed={time.monotonic() - started:.2f}s", flush=True)
            return

    @classmethod
    def run(cls, options):
        """Validate the plan and run independent native benchmark steps.

        Args:
            options (Namespace): Target, concurrency, duration and profile.

        Returns:
            int: Nonzero when any native step, metric check or recovery probe fails.

        Raises:
            ValueError: The plan, client or initial endpoint is invalid.
        """
        if options.path not in (*PATHS, PAYLOAD) or (
            options.port is not None and not 1 <= options.port <= 65535
        ):
            raise ValueError("Choose a supported path and a port from 1 to 65535")
        if not 1 <= options.threads <= 32 or not 1 <= options.duration <= 120:
            raise ValueError("Use 1–32 threads and 1–120 seconds per step")
        if not 1 <= len(options.connections) <= 12 or any(not 1 <= n <= 2048 for n in options.connections):
            raise ValueError("Use 1–12 steps of 1–2048 connections each")
        isolated = options.port is None
        policy = getattr(options, "policy", False)

        if not isolated and policy:
            raise ValueError("--policy only configures an isolated server")
        encodings = getattr(options, "encoding", None) or ("identity",)
        if not set(encodings) <= set(ENCODINGS) or len(encodings) != len(set(encodings)):
            raise ValueError("Choose each encoding at most once")
        if options.path == PAYLOAD:
            if not isolated or policy:
                raise ValueError("The synthetic payload requires an isolated capacity worker")
        elif tuple(encodings) != ("identity",):
            raise ValueError("Use the isolated synthetic payload for non-identity encoding checks")
        mode = getattr(options, "mode", None) or ("overload" if policy else "normal")
        if mode == "spike" and (
            len(options.connections) != 3
            or options.connections[1] <= max(options.connections[0], options.connections[-1])
        ):
            raise ValueError("Spike mode requires three steps with the highest load in the middle")
        if not 0 < getattr(options, "min_rps", 1.0) < float("inf") or not 0 < getattr(
            options, "max_p99_ms", 250.0
        ) < float("inf"):
            raise ValueError("Normal throughput and latency targets must be finite and positive")
        reuse = getattr(options, "reuse_worker", False) or mode == "spike"
        if reuse and not isolated:
            raise ValueError("Worker reuse only applies to isolated benchmarks")
        binary = shutil.which("wrk")
        if not binary and not options.dry_run:
            raise ValueError("Install native wrk first (brew install wrk on macOS)")
        failed = False
        with TemporaryDirectory(prefix="local-wrk-") as folder:
            directory = Path(folder)
            script = directory / "requests.lua"
            script.write_text(LUA, encoding="utf-8")

            for encoding in encodings:
                shared = (
                    cls._isolated(directory, max(options.connections), policy, options.path, encoding)
                    if reuse and not options.dry_run
                    else nullcontext(None)
                )
                with shared as session:
                    if cls._series(options, binary, script, policy, encoding, mode, session):
                        failed = True
        return int(failed)

    @classmethod
    def _series(cls, options, binary, script, policy, encoding, mode, session):
        """Run a sequence of measurements for one representation.

        Args:
            options (Namespace): Validated benchmark settings.
            binary (str): Native wrk executable, unused for dry runs.
            script (Path): Temporary Lua program.
            policy (bool): Whether to preserve production quotas in the worker.
            encoding (str): Representation being measured.
            mode (str): Apply normal thresholds, allow overload or gate only the baseline and recovery phases.
            session (tuple | None): Pinned worker shared across all steps, if requested.

        Returns:
            bool: True if any step failed.

        Raises:
            ValueError: The worker failed its initial preflight.
        """
        failed = False
        directory = script.parent
        isolated = options.port is None
        for index, n in enumerate(options.connections):
            threads = min(n, options.threads)
            while n % threads:
                threads -= 1
            normal = mode == "normal" or (mode == "spike" and index != 1)
            plan = (
                f"connections={n} threads={threads} duration={options.duration}s "
                f"encoding={encoding} mode={'normal' if normal else 'overload'}"
            )
            if options.dry_run:
                target = options.port if not isolated else ("policy" if policy else "capacity")
                print(f"GET {options.path} loopback={target} {plan}")
                continue
            if session is not None:
                worker = nullcontext(session)
            elif isolated:
                worker = cls._isolated(directory, n, policy, options.path, encoding)
            else:
                worker = nullcontext((options.port, cls._credentials(options.path), None))
            with worker as (port, credentials, expected):
                url = f"http://127.0.0.1:{port}{options.path}"
                print(f"GET {url} {plan}", flush=True)
                if not isolated:
                    cls._preflight(port, options.path, credentials)
                command = [
                    binary,
                    "--latency",
                    "-t",
                    str(threads),
                    "-c",
                    str(n),
                    "-d",
                    f"{options.duration}s",
                    "--timeout",
                    "10s",
                    "-s",
                    str(script),
                    url,
                ]
                try:
                    result = subprocess.run(
                        command,
                        env={**credentials, "WRK_RUN": secrets.token_hex(12)},
                        timeout=options.duration + 30,
                        stdout=subprocess.PIPE,
                        text=True,
                        check=False,
                    )
                    print(result.stdout, end="", flush=True)
                    if result.returncode:
                        raise ValueError(f"wrk exited with status {result.returncode}")
                    check_results(
                        result.stdout,
                        encoding=encoding,
                        normal=normal,
                        min_rps=getattr(options, "min_rps", 1.0),
                        max_p99_ms=getattr(options, "max_p99_ms", 250.0),
                    )
                except (ValueError, subprocess.TimeoutExpired) as error:
                    print(f"FAIL connections={n}: {error}", flush=True)
                    failed = True
                try:
                    cls._recover(port, options.path, credentials, expected)
                except ValueError as error:
                    print(f"FAIL connections={n}: {error}", flush=True)
                    failed = True
                    if not isolated or session is not None:
                        break
        return failed


def main():
    """Parse the command and return the benchmark exit status.

    Args:
        None.

    Returns:
        int: Exit status for the process.

    Raises:
        SystemExit: Invalid input or failed preflight.
    """
    parser = argparse.ArgumentParser(description="Local HTTP GET benchmark using native wrk")
    parser.add_argument(
        "--port", type=int, help="Attach to an existing loopback service instead of starting one"
    )
    parser.add_argument(
        "--policy", action="store_true", help="Keep the service limits on a disposable worker"
    )
    parser.add_argument("--path", choices=(*PATHS, PAYLOAD))
    parser.add_argument(
        "--encoding", nargs="+", choices=ENCODINGS, help="Compare a fixed isolated JSON response"
    )
    parser.add_argument(
        "--mode",
        choices=("normal", "overload", "spike"),
        help="Normal rejects 429/503, overload checks recovery, spike gates its first and last steps",
    )
    parser.add_argument(
        "--reuse-worker", action="store_true", help="Keep one isolated worker alive across steps"
    )
    parser.add_argument(
        "--min-rps", type=float, default=1.0, help="Minimum successes per second during normal load"
    )
    parser.add_argument(
        "--max-p99-ms", type=float, default=250.0, help="Maximum successful p99 during normal load"
    )
    parser.add_argument("-c", "--connections", type=int, nargs="+", default=[32])
    parser.add_argument("-t", "--threads", type=int, default=4)
    parser.add_argument("-d", "--duration", type=int, default=5, help="Seconds per step")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without making requests")
    try:
        options = parser.parse_args()
        if options.encoding and options.path is None:
            options.path = PAYLOAD
        if options.path is None:
            options.path = "/health"
        return WrkUtility.run(options)
    except (OSError, ValueError, http.client.HTTPException, subprocess.TimeoutExpired) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
