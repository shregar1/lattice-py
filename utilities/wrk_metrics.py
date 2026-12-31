"""Measure successful and rejected wrk responses independently.

Import LUA and check_results from utilities.wrk_metrics.

Class:
    None.

Method:
    benchmark_body() (bytes): Generate a deterministic collection of synthetic order summaries.
    check_results(output, encoding=None, normal=False, min_rps=1.0, max_p99_ms=250.0) (None): Validate a single native client's measurements.

Var:
    LUA (str): wrk callbacks with a bounded latency histogram for each outcome.

Example:
    >>> from utilities.wrk_metrics import LUA
    >>> "function response" in LUA
    True
"""

import json
import re


PAYLOAD = "/_bench/payload"
ENCODINGS = ("identity", "gzip", "br", "zstd")


def benchmark_body():
    """Generate a deterministic collection of synthetic order summaries.

    Args:
        None.

    Returns:
        bytes: A fixed JSON response independent of live data or request credentials.

    Raises:
        None.
    """
    rows = [
        {
            "order": number,
            "region": ("AMERICA", "ASIA", "EUROPE", "AFRICA")[number % 4],
            "ship_date": f"1997-{number % 12 + 1:02d}-{number % 28 + 1:02d}",
            "quantity": 1 + number % 50,
            "net_cents": (number * 12347) % 1000000,
        }
        for number in range(256)
    ]
    return json.dumps({"data": rows}, separators=(",", ":")).encode()


# wrk invokes one Lua state per thread, with many outstanding connections. A
# per-thread FIFO would pair the wrong timestamps when responses arrive out of
# order. Echo the timestamp in the unique reference instead. This needs neither
# an outstanding-request map nor cleanup callbacks for dropped connections.
LUA = r"""
local ffi = require("ffi")
ffi.cdef[[
    typedef struct { long sec; long nsec; } wrk_clock_ts;
    int clock_gettime(int clock, wrk_clock_ts *out);
]]
local clock = assert(({ OSX = 6, Linux = 1 })[ffi.os], "Use LuaJIT wrk on macOS or Linux")
local t = ffi.new("wrk_clock_ts[1]")
local function micros()
    assert(ffi.C.clock_gettime(clock, t) == 0, "Monotonic clock unavailable")
    return tonumber(t[0].sec) * 1000000 + math.floor(tonumber(t[0].nsec) / 1000)
end

local threads, seq = {}, 0
local prefix, device, token = os.getenv("WRK_RUN"), os.getenv("WRK_DEVICE"), os.getenv("WRK_BEARER")
local encoding = os.getenv("WRK_ENCODING") or "identity"
local groups = {"2xx", "429", "503", "other"}
local ratio = 1.005
local width = math.log(ratio)
counts, bins, missing, wire, mismatches = {}, {}, 0, 0, 0

function setup(thread)
    thread:set("worker", #threads + 1)
    table.insert(threads, thread)
end

function request()
    seq = seq + 1
    local ref = string.format("%s-%d-%d-%.0f", prefix, worker or 0, seq, micros())
    local headers = {["X-Reference-ID"] = ref, ["X-Device-Fingerprint"] = device}
    headers["Accept-Encoding"] = encoding
    if token then headers["Authorization"] = "Bearer " .. token end
    return wrk.format("GET", wrk.path, headers)
end

function response(status, headers, body)
    local finish = micros()
    local group = status >= 200 and status < 300 and "2xx"
        or status == 429 and "429" or status == 503 and "503" or "other"
    counts[group] = (counts[group] or 0) + 1
    if group == "2xx" then
        local actual = headers["content-encoding"] or headers["Content-Encoding"]
        if not actual and encoding ~= "identity" then
            for name, value in pairs(headers) do
                if string.lower(name) == "content-encoding" then actual = value; break end
            end
        end
        if string.lower(actual or "identity") ~= encoding then mismatches = mismatches + 1 end
        wire = wire + #body
    end
    local ref = headers["x-reference-id"] or headers["X-Reference-ID"]
    if not ref then
        for name, value in pairs(headers) do
            if string.lower(name) == "x-reference-id" then ref = value; break end
        end
    end
    local run, id, sent = string.match(ref or "", "^(%x+)%-(%d+)%-%d+%-(%d+)$")
    if run ~= prefix or tonumber(id) ~= worker or not sent or tonumber(sent) > finish then
        missing = missing + 1
        return
    end
    -- Bin upper edges overestimate positive durations by at most 0.5%.
    local us = math.max(1, finish - tonumber(sent))
    local index = math.ceil(math.log(us) / width)
    local key = group .. "/" .. index
    bins[key] = (bins[key] or 0) + 1
end

function done(summary, latency, requests)
    local totals, hist, lost, bytes, wrong = {}, {}, 0, 0, 0
    for _, group in ipairs(groups) do totals[group] = 0; hist[group] = {} end
    for _, thread in ipairs(threads) do
        for group, count in pairs(thread:get("counts")) do totals[group] = totals[group] + count end
        lost = lost + thread:get("missing")
        bytes = bytes + thread:get("wire")
        wrong = wrong + thread:get("mismatches")
        for key, count in pairs(thread:get("bins")) do
            local group, bin = string.match(key, "^(.+)/(%d+)$")
            local list = hist[group]
            list[tonumber(bin)] = (list[tonumber(bin)] or 0) + count
        end
    end
    print(string.format("HTTP 2xx=%d 429=%d 503=%d other=%d successful/s=%.2f",
        totals["2xx"], totals["429"], totals["503"], totals.other,
        totals["2xx"] * 1000000 / math.max(1, summary.duration)))
    print(string.format("Wire 2xx encoding=%s mismatches=%d body_bytes=%.0f bytes_per_success=%.2f",
        encoding, wrong, bytes, bytes / math.max(1, totals["2xx"])))
    local errors = summary.errors
    print(string.format("Socket errors connect=%d read=%d write=%d timeout=%d",
        errors.connect, errors.read, errors.write, errors.timeout))
    print(string.format("Measured responses=%d missing_references=%d", summary.requests, lost))
    if summary.requests > 0 then
        print(string.format("All responses p50=%.2fms p95=%.2fms p99=%.2fms",
            latency:percentile(50)/1000, latency:percentile(95)/1000, latency:percentile(99)/1000))
    end
    for _, group in ipairs(groups) do
        local keys, samples = {}, 0
        for bin, count in pairs(hist[group]) do
            table.insert(keys, bin)
            samples = samples + count
        end
        if samples > 0 then
            table.sort(keys)
            local function percentile(p)
                local position = math.ceil(samples * p / 100)
                for _, bin in ipairs(keys) do
                    position = position - hist[group][bin]
                    if position <= 0 then return ratio ^ bin / 1000 end
                end
            end
            print(string.format("Latency %s samples=%d p50=%.3fms p95=%.3fms p99=%.3fms",
                group, samples, percentile(50), percentile(95), percentile(99)))
        end
    end
end
"""


def check_results(output, *, encoding=None, normal=False, min_rps=1.0, max_p99_ms=250.0):
    """Validate a single native client's measurements.

    Args:
        output (str): Captured stdout from one wrk step.
        encoding (str | None): Require reporting and matching this content encoding for every success.
        normal (bool): Require no rate or concurrency rejections and enforce performance thresholds.
        min_rps (float): Minimum successful requests per second in normal mode.
        max_p99_ms (float): Maximum p99 latency of successful requests in normal mode.

    Returns:
        None.

    Raises:
        ValueError: A metric is missing, the run had errors or no requests succeeded.
    """
    http = re.search(
        r"^HTTP 2xx=(\d+) 429=(\d+) 503=(\d+) other=(\d+) successful/s=([0-9]+(?:\.[0-9]+)?)$",
        output,
        re.MULTILINE,
    )
    sockets = re.search(
        r"^Socket errors connect=(\d+) read=(\d+) write=(\d+) timeout=(\d+)$", output, re.MULTILINE
    )
    measured = re.search(r"^Measured responses=(\d+) missing_references=(\d+)$", output, re.MULTILINE)
    if not http or not sockets or not measured:
        raise ValueError("Incomplete native metrics. Use LuaJIT wrk on macOS or Linux.")
    counts = list(map(int, http.groups()[:4]))
    if sum(map(int, sockets.groups())):
        raise ValueError(sockets.group())
    if not counts[0]:
        raise ValueError("Zero successful requests")
    if counts[3]:
        raise ValueError("Unexpected HTTP status")
    if sum(counts) != int(measured[1]) or int(measured[2]):
        raise ValueError("Response counts or echoed request references are incomplete")
    if encoding is not None:
        wire = re.search(
            r"^Wire 2xx encoding=(\w+) mismatches=(\d+) body_bytes=(\d+) bytes_per_success=[\d.]+$",
            output,
            re.MULTILINE,
        )
        if not wire or wire[1] != encoding or int(wire[2]) or not int(wire[3]):
            raise ValueError(f"Missing or mismatched wire encoding and byte counts for {encoding}")
    if normal:
        if counts[1] or counts[2]:
            raise ValueError("Normal load rejected requests with 429 or 503")
        if float(http[5]) < min_rps:
            raise ValueError(f"Successful throughput below {min_rps:g} requests/s")
    for group, count in zip(("2xx", "429", "503"), counts):
        if not count:
            continue
        latency = re.search(
            rf"^Latency {group} samples={count} p50=[\d.]+ms p95=[\d.]+ms p99=(\d+(?:\.\d+)?)ms$",
            output,
            re.MULTILINE,
        )
        if not latency:
            raise ValueError(f"Missing latency samples for {group}")
        if normal and group == "2xx" and float(latency[1]) > max_p99_ms:
            raise ValueError(f"Successful p99 above {max_p99_ms:g} ms")
