"""Check native response accounting and timing independently of a TCP listener.

Run python -m unittest tests.utilities.test_wrk_metrics from the repository root.

Class:
    WrkMetricsTests: Exercise the Lua callbacks and the client result checks.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import shutil
import subprocess
from unittest import TestCase, skipUnless

from tests.utilities.abstraction import IUtilityTest
from utilities.wrk_metrics import LUA, check_results


class WrkMetricsTests(IUtilityTest, TestCase):
    """Exercise the Lua callbacks and the client result checks.

    Attributes:
        None.

    Methods:
        test_normal_targets() (None): Enforce throughput, tail latency, successful wire bytes and no rejections.
        test_failed_run() (None): Reject missing reports, incorrect counts and transport errors.
        test_out_of_order() (None): Exercise the actual Lua callbacks with overlapping request references.

    Example:
        None.
    """

    def test_normal_targets(self):
        """Enforce throughput, tail latency, successful wire bytes and no rejections.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        good = (
            "HTTP 2xx=10 429=0 503=0 other=0 successful/s=2.00\n"
            "Wire 2xx encoding=gzip mismatches=0 body_bytes=190 bytes_per_success=19.00\n"
            "Socket errors connect=0 read=0 write=0 timeout=0\n"
            "Measured responses=10 missing_references=0\n"
            "Latency 2xx samples=10 p50=1.02ms p95=2.02ms p99=2.05ms\n"
        )
        targets = {"encoding": "gzip", "normal": True, "min_rps": 2.0, "max_p99_ms": 2.05}
        check_results(good, **targets)
        for bad in (
            good.replace("encoding=gzip", "encoding=identity"),
            good.replace("mismatches=0", "mismatches=1"),
            good.replace("body_bytes=190", "body_bytes=0"),
            good.replace("successful/s=2.00", "successful/s=1.99"),
            good.replace("p99=2.05", "p99=2.06"),
        ):
            with self.subTest(report=bad), self.assertRaises(ValueError):
                check_results(bad, **targets)
        overload = good.replace("503=0", "503=1").replace("responses=10", "responses=11")
        overload += "Latency 503 samples=1 p50=0.55ms p95=0.55ms p99=0.55ms\n"
        check_results(overload, encoding="gzip")
        with self.assertRaisesRegex(ValueError, "429 or 503"):
            check_results(overload, **targets)

    def test_failed_run(self):
        """Reject missing reports, incorrect counts and transport errors.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        good = (
            "HTTP 2xx=9 429=0 503=1 other=0 successful/s=1.80\n"
            "Socket errors connect=0 read=0 write=0 timeout=0\n"
            "Measured responses=10 missing_references=0\n"
            "Latency 2xx samples=9 p50=1.02ms p95=2.02ms p99=2.02ms\n"
            "Latency 503 samples=1 p50=0.55ms p95=0.55ms p99=0.55ms\n"
        )
        check_results(good)
        for bad in (
            "",
            good.replace("2xx=9", "2xx=0"),
            good.replace("read=0", "read=142"),
            good.replace("other=0", "other=1"),
            good.replace("samples=9", "samples=8"),
            good.replace("responses=10", "responses=9"),
            good.replace("missing_references=0", "missing_references=1"),
            good.split("Latency 503")[0],
        ):
            with self.subTest(report=bad), self.assertRaises(ValueError):
                check_results(bad)

    @skipUnless(shutil.which("luajit"), "LuaJIT is optional for the offline callback test")
    def test_out_of_order(self):
        """Exercise the actual Lua callbacks with overlapping request references.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        test = r"""
local thread = {
    set = function(self, k, v) _G[k] = v end,
    get = function(self, k) return _G[k] end
}
wrk = { path = "/health", format = function(method, path, headers)
    assert(method == "GET" and path == "/health")
    assert(headers["X-Device-Fingerprint"] == "probe")
    assert(headers["Accept-Encoding"] == "br")
    return headers["X-Reference-ID"]
end }
setup(thread)
local first, second, third = request(), request(), request()
assert(first ~= second and #first <= 128)
response(503, {["X-Reference-Id"] = second}, "")
response(200, {["x-reference-id"] = first, ["Content-Encoding"] = "br"}, "123456")
response(429, {["X-Reference-ID"] = third}, "")
local summary = {requests=3, duration=500000, errors={connect=0,read=0,write=0,timeout=0}}
done(summary, {percentile=function() return 1000 end}, {})
response(200, {}, "")
response(200, {["x-reference-id"]="0000-1-1-1"}, "")
assert(missing == 2)
"""
        result = subprocess.run(
            [shutil.which("luajit"), "-"],
            input=LUA + test,
            env={"WRK_RUN": "abc123", "WRK_DEVICE": "probe", "WRK_ENCODING": "br"},
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2xx=1 429=1 503=1 other=0 successful/s=2.00", result.stdout)
        self.assertIn("encoding=br mismatches=0 body_bytes=6 bytes_per_success=6.00", result.stdout)
        check_results(result.stdout, encoding="br")
