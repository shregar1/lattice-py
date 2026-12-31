"""Test the local wrk utility without a network listener.

Run python -m unittest tests.utilities.test_wrk from the repository root.

Class:
    WrkTests: Verify local scope, identity handling and wrk execution.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import gzip
import os
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from tests.utilities.abstraction import IUtilityTest
from utilities.hmac import DeviceHMAC, KEY_ENV
from utilities.wrk import DEVICE_ENV, PATHS, WrkUtility
from utilities.wrk_metrics import PAYLOAD, benchmark_body


class WrkTests(IUtilityTest, TestCase):
    """Exercise the local wrk launcher.

    Attributes:
        None.

    Methods:
        test_identity_and_gzip() (None): Reject mismatched encodings and incorrect content.
        test_shared_worker() (None): Reuse a worker across stages of a spike.
        test_payload_scope() (None): Limit compression benchmarks to temporary workers.
        test_private_worker() (None): Test isolation, socket budgets and cleanup.
        test_worker_readiness_failure() (None): Bound startup waiting and propagate unexpected failures.
        test_worker_results() (None): Detect invalid metrics and continue across isolated steps.
        test_recovery() (None): Check transient recovery and data stability.
        test_worker_binding() (None): Enforce private worker bindings.
        test_launch() (None): Check static loopback targets, concurrency and secrets.
        test_validation() (None): Reject invalid input and failed preflight before invoking wrk.

    Example:
        None.
    """

    def test_identity_and_gzip(self):
        """Reject mismatched encodings and incorrect content.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        body = benchmark_body()
        self.assertGreater(len(body), 1024)
        response = Mock()
        with redirect_stdout(StringIO()) as output:
            for encoding, wire in (("gzip", gzip.compress(body)), ("identity", body)):
                response.getheader.return_value = encoding
                response.read.return_value = wire
                self.assertEqual(WrkUtility._verify_payload(response, encoding), body)
                self.assertIn(f"wire_body_bytes={len(wire)}", output.getvalue())
        with self.assertRaisesRegex(ValueError, "Expected gzip"):
            WrkUtility._verify_payload(response, "gzip")
        response.getheader.return_value = "gzip"
        with self.assertRaisesRegex(ValueError, "Invalid gzip"):
            WrkUtility._verify_payload(response, "gzip")
        response.read.return_value = gzip.compress(body + b" ")
        with self.assertRaisesRegex(ValueError, "payload changed"):
            WrkUtility._verify_payload(response, "gzip")

    def test_shared_worker(self):
        """Reuse a worker across stages of a spike.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        options = Namespace(
            port=None,
            path=PAYLOAD,
            encoding=["gzip", "br"],
            connections=[4, 256, 4],
            mode="spike",
            threads=4,
            duration=1,
            dry_run=False,
        )
        with (
            patch("utilities.wrk.shutil.which", return_value="wrk"),
            patch.object(WrkUtility, "_isolated") as worker,
            patch.object(WrkUtility, "_recover") as recover,
            patch("utilities.wrk.subprocess.run") as run,
            patch("utilities.wrk.check_results") as check,
            redirect_stdout(StringIO()),
        ):
            worker.return_value.__enter__.return_value = 8100, {"WRK_DEVICE": "ephemeral"}, b"bytes"
            run.return_value.returncode = 0
            run.return_value.stdout = "report"
            self.assertEqual(WrkUtility.run(options), 0)
            self.assertEqual([call.args[1] for call in worker.call_args_list], [256, 256])
            self.assertEqual(recover.call_count, 6)
            self.assertEqual(
                [call.kwargs["normal"] for call in check.call_args_list], [True, False, True] * 2
            )
            self.assertEqual(
                [call.kwargs["encoding"] for call in check.call_args_list], ["gzip"] * 3 + ["br"] * 3
            )

    def test_payload_scope(self):
        """Limit compression benchmarks to temporary workers.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        opts = Namespace(
            port=None,
            path=PAYLOAD,
            encoding=["gzip"],
            connections=[1],
            threads=1,
            duration=1,
            dry_run=True,
            policy=False,
            min_rps=20,
            max_p99_ms=250,
            mode="normal",
        )
        for name, value in (
            ("port", 8100),
            ("path", "/health"),
            ("policy", True),
            ("encoding", ["gzip", "gzip"]),
            ("encoding", ["bad"]),
            ("min_rps", float("nan")),
            ("max_p99_ms", 0),
            ("mode", "spike"),
        ):
            with self.subTest(name=name), patch.object(opts, name, value), self.assertRaises(ValueError):
                WrkUtility.run(opts)
        with (
            patch.dict(
                os.environ, {"HTTP_COMPRESSION": "br,gzip", "HTTP_COMPRESSION_MIN_BYTES": "500"}, clear=True
            ),
            patch("utilities.wrk.socket.socket"),
            patch("utilities.wrk.subprocess.Popen") as launch,
            patch.object(WrkUtility, "_preflight", return_value=benchmark_body()),
            redirect_stdout(StringIO()),
        ):
            launch.return_value.__enter__.return_value.poll.return_value = None
            with WrkUtility._isolated(Path("/tmp"), 4, False, PAYLOAD, "gzip") as (_, credentials, _):
                env = launch.call_args.kwargs["env"]
                self.assertEqual(env["HTTP_COMPRESSION"], "br,gzip")
                self.assertEqual(env["HTTP_COMPRESSION_MIN_BYTES"], "500")
                self.assertEqual(env["WRK_PAYLOAD"], "1")
                self.assertEqual(credentials["WRK_ENCODING"], "gzip")
                self.assertIn("WRK_BEARER", credentials)
                self.assertNotIn("WRK_JWT_SECRET", credentials)
                self.assertNotIn(credentials["WRK_BEARER"], str(launch.call_args.args))

    def test_launch(self):
        """Check static loopback targets, concurrency and secrets.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        options = Namespace(
            port=8100, path=PATHS[-1], connections=[1, 65], threads=4, duration=2, dry_run=False
        )
        with (
            patch.dict(os.environ, {KEY_ENV: "ab" * 32, "WAREHOUSE_TOKEN": "local-test"}, clear=True),
            patch("utilities.wrk.shutil.which", return_value="/local/wrk"),
            patch("utilities.wrk.http.client.HTTPConnection") as http,
            patch("utilities.wrk.subprocess.run") as run,
            redirect_stdout(StringIO()),
            patch("utilities.wrk.check_results") as check,
        ):
            conn = http.return_value
            conn.getresponse.return_value.read.return_value = b'{"data":{"release":"stable"}}'
            run.return_value.stdout = "results"
            conn.getresponse.return_value.status = 200
            conn.getresponse.return_value.getheader.side_effect = lambda name: conn.request.call_args.kwargs[
                "headers"
            ][name]
            run.return_value.returncode = 0
            self.assertEqual(WrkUtility.run(options), 0)
            self.assertEqual(http.call_count, 4)
            http.assert_called_with("127.0.0.1", 8100, timeout=10)
            self.assertEqual(check.call_count, 2)
            self.assertEqual(run.call_count, 2)
            for call, n in zip(run.call_args_list, options.connections):
                argv, env = call.args[0], call.kwargs["env"]
                self.assertEqual(argv[-1], f"http://127.0.0.1:8100{options.path}")
                self.assertEqual(int(argv[argv.index("-c") + 1]), n)
                self.assertEqual(n % int(argv[argv.index("-t") + 1]), 0)
                self.assertNotIn(KEY_ENV, env)
                self.assertTrue(DeviceHMAC.from_env().verify(env["WRK_DEVICE"]))
                self.assertNotIn(env["WRK_DEVICE"], str(argv))
                self.assertNotIn("local-test", str(argv))
                self.assertNotIn("WAREHOUSE_TOKEN", env)

    def test_validation(self):
        """Reject invalid input and failed preflight before invoking wrk.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        options = Namespace(port=8100, path="/health", connections=[64], threads=4, duration=1, dry_run=False)
        with (
            patch.dict(os.environ, {DEVICE_ENV: DeviceHMAC(bytes(32)).issue()}, clear=True),
            patch("utilities.wrk.shutil.which", return_value="/local/wrk"),
            patch("utilities.wrk.http.client.HTTPConnection") as http,
            patch("utilities.wrk.subprocess.run") as run,
        ):
            for field, bad in (
                ("connections", [0]),
                ("connections", [2049]),
                ("path", "/refresh"),
                ("duration", 0),
                ("port", 65536),
                ("threads", 0),
            ):
                with (
                    self.subTest(field=field),
                    patch.object(options, field, bad),
                    self.assertRaises(ValueError),
                ):
                    WrkUtility.run(options)
            http.assert_not_called()
            for code in (200, 401, 429):
                http.return_value.getresponse.return_value.status = code
                with self.assertRaisesRegex(ValueError, "preflight"):
                    WrkUtility.run(options)
            run.assert_not_called()

    def test_private_worker(self):
        """Verify credentials, inherited environment and cleanup of a private worker.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        with (
            patch.dict(os.environ, {KEY_ENV: "ab" * 32, "DATABASE_URL": "private"}, clear=True),
            patch("utilities.wrk.socket.socket") as listener,
            patch("utilities.wrk.subprocess.Popen") as launch,
            patch.object(WrkUtility, "_preflight") as probe,
            patch("utilities.wrk.time.sleep") as sleep,
            redirect_stdout(StringIO()) as output,
        ):
            bound = listener.return_value.__enter__.return_value
            bound.getsockname.return_value = ("127.0.0.1", 40123)
            bound.fileno.return_value = 23
            bound.getsockopt.side_effect = OSError(42, "Protocol not available")
            probe.side_effect = [ConnectionRefusedError(), {"release": "original"}]
            child = launch.return_value.__enter__.return_value
            child.poll.return_value = None
            with (
                self.assertRaisesRegex(RuntimeError, "interrupted"),
                WrkUtility._isolated(Path("/tmp"), 2048, False, PATHS[-1]) as (port, credentials, data),
            ):
                self.assertEqual(port, 40123)
                self.assertEqual(data, {"release": "original"})
                bound.getsockopt.assert_not_called()
                sleep.assert_called_once_with(0.05)
                probe.assert_called_with(port, PATHS[-1], credentials)
                self.assertEqual(probe.call_count, 2)
                bound.bind.assert_called_once_with(("127.0.0.1", 0))
                env = launch.call_args.kwargs["env"]
                self.assertNotIn("DATABASE_URL", env)
                self.assertNotEqual(env[KEY_ENV], os.environ[KEY_ENV])
                self.assertTrue(DeviceHMAC(bytes.fromhex(env[KEY_ENV])).verify(credentials["WRK_DEVICE"]))
                self.assertNotIn(KEY_ENV, credentials)
                self.assertEqual(launch.call_args.args[0][-2:], ["2112", "capacity"])
                self.assertNotIn(env[KEY_ENV], str(launch.call_args.args))
                self.assertNotIn(env[KEY_ENV], output.getvalue())
                raise RuntimeError("interrupted")
            child.terminate.assert_called_once()
            child.wait.assert_called_once_with(timeout=15)
            child.poll.return_value = 1
            with (
                self.assertRaisesRegex(ValueError, "failed to start .*exit 1"),
                WrkUtility._isolated(Path("/tmp"), 2048, True, PATHS[-1]),
            ):
                self.fail("Worker should not be available")
            self.assertEqual(launch.call_args.args[0][-2:], ["512", "policy"])

    def test_worker_readiness_failure(self):
        """Bound startup waiting and propagate unexpected failures.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        with (
            patch("utilities.wrk.socket.socket"),
            patch("utilities.wrk.subprocess.Popen") as launch,
            patch.object(WrkUtility, "_preflight") as probe,
            patch("utilities.wrk.time.sleep") as sleep,
            redirect_stdout(StringIO()),
        ):
            child = launch.return_value.__enter__.return_value
            child.poll.return_value = None
            probe.side_effect = ValueError("HTTP 401")
            with (
                self.assertRaisesRegex(ValueError, "HTTP 401"),
                WrkUtility._isolated(Path("/tmp"), 1, False, PATHS[-1]),
            ):
                self.fail("A rejected preflight must stop the run")
            sleep.assert_not_called()
            probe.side_effect = ConnectionRefusedError()
            with (
                patch("utilities.wrk.time.monotonic", side_effect=[0, 1, 120]),
                self.assertRaisesRegex(ValueError, "within 120s"),
                WrkUtility._isolated(Path("/tmp"), 1, False, PATHS[-1]),
            ):
                self.fail("An unavailable worker must time out")
            sleep.assert_called_once_with(0.05)
            self.assertEqual(child.terminate.call_count, 2)

    def test_worker_results(self):
        """Fail a bad measurement but recover and attempt the next isolated step.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        options = Namespace(
            port=None, path=PATHS[-1], connections=[32, 512], threads=4, duration=2, dry_run=False
        )
        with (
            patch.dict(os.environ, {}, clear=True),
            patch("utilities.wrk.shutil.which", return_value="/local/wrk"),
            patch.object(WrkUtility, "_isolated") as worker,
            patch.object(WrkUtility, "_preflight", return_value={"stable": True}) as probe,
            patch("utilities.wrk.subprocess.run") as run,
            patch("utilities.wrk.check_results", side_effect=[ValueError("zero success"), None]),
            redirect_stdout(StringIO()) as output,
        ):
            worker.return_value.__enter__.return_value = 8100, {"WRK_DEVICE": "ephemeral"}, {"stable": True}
            run.return_value.returncode = 0
            run.return_value.stdout = "sample"
            self.assertEqual(WrkUtility.run(options), 1)
            self.assertEqual(run.call_count, 2)
            self.assertEqual(worker.call_count, 2)
            self.assertEqual(probe.call_count, 2)  # Recovery only. Startup already read the endpoint.
            self.assertIn("zero success", output.getvalue())
            self.assertEqual(output.getvalue().count("Recovery GET"), 2)
            options.dry_run = True
            self.assertEqual(WrkUtility.run(options), 0)
            self.assertEqual(worker.call_count, 2)
            self.assertEqual(run.call_count, 2)

    def test_recovery(self):
        """Check overload recovery and detect unexpected changes after read-only traffic.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        with (
            patch.object(WrkUtility, "_preflight") as probe,
            patch("utilities.wrk.time.sleep") as sleep,
            redirect_stdout(StringIO()),
        ):
            probe.side_effect = [ConnectionResetError(), {"release": "old"}, {"release": "changed"}]
            WrkUtility._recover(8100, PATHS[-1], {}, {"release": "old"})
            sleep.assert_called_once_with(1)
            with self.assertRaisesRegex(ValueError, "data changed"):
                WrkUtility._recover(8100, PATHS[-1], {}, {"release": "old"})

    def test_worker_binding(self):
        """Refuse invalid listener profiles before creating application resources.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        from scripts.wrk_server import _serve

        for host, sockets, policy in (
            ("0.0.0.0", 512, False),
            ("127.0.0.1", 2113, False),
            ("127.0.0.1", 600, True),
        ):
            listener = Mock()
            listener.getsockname.return_value = (host, 9000)
            with self.assertRaisesRegex(ValueError, "loopback"):
                _serve(listener, Path("/tmp"), sockets, policy)
