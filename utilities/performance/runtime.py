"""Measure response cost and manage bounded read execution.

Use one RequestBudget per application. Metric names never contain request data.

Class:
    RequestBudget: Limit admission and propagate read deadlines.

Method:
    measure(name) (Iterator): Time a named database or export operation.
    record_compression(encoding, raw, encoded, elapsed_seconds) (None): Count codec work and bytes.
    snapshot() (dict): Copy fixed-cardinality counters and process gauges.
    monitor_loop() (AsyncIterator): Sample scheduling lag for the application lifespan.

Var:
    None.

Example:
    >>> from utilities.performance import snapshot
    >>> "process_cpu_seconds" in snapshot()
    True
"""

import asyncio
import psutil
import time
from contextlib import asynccontextmanager, contextmanager, suppress
from threading import Lock

from opentelemetry import trace
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram

from utilities.performance.abstraction import IPerformanceUtility

REGISTRY = CollectorRegistry()
_LATENCY = Histogram(
    "lattice_operation_seconds",
    "Wall time of bounded operations.",
    ("operation",),
    buckets=(0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1, 5, 30),
    registry=REGISTRY,
)
_COMPRESSED = Counter(
    "lattice_compression_bytes",
    "Response bytes before and after encoding.",
    ("encoding", "stage"),
    registry=REGISTRY,
)
_TIMEOUTS = Counter("lattice_read_deadline_exceeded", "Reads cancelled before headers.", registry=REGISTRY)
_LIMIT = Gauge("lattice_admission_limit", "Current worker admission ceiling.", registry=REGISTRY)
_LAG = Gauge("lattice_event_loop_lag_seconds", "Most recent scheduler delay.", registry=REGISTRY)
_CPU = Gauge("lattice_process_cpu_seconds", "Worker CPU time.", registry=REGISTRY)
_MEMORY = Gauge("lattice_process_resident_memory_bytes", "Current worker resident memory.", registry=REGISTRY)
_CPU.set_function(time.process_time)
_MEMORY.set_function(lambda: psutil.Process().memory_info().rss)
_TRACER = trace.get_tracer("lattice.runtime")
_PARENT = TraceContextTextMapPropagator()


@contextmanager
def measure(name):
    """Measure one fixed operation without recording SQL, values or exceptions.

    Args:
        name (str): Operation from the internal allowlist.

    Returns:
        Iterator: Timing scope around the operation.

    Raises:
        ValueError: Unknown operation name.
    """
    if name not in {"db_query", "db_checkout", "export", "provider"}:
        raise ValueError("Unsupported timing operation")
    started = time.perf_counter()
    try:
        with _TRACER.start_as_current_span(name, record_exception=False, set_status_on_exception=False):
            yield
    finally:
        _LATENCY.labels(name).observe(time.perf_counter() - started)


def record_compression(encoding, raw, encoded, elapsed_seconds):
    """Count input and output bytes separately to measure actual savings.

    Args:
        encoding (str): Negotiated content coding.
        raw (int): Original payload length.
        encoded (int): Bytes sent after the compression decision.
        elapsed_seconds (float): Time spent applying this codec.

    Returns:
        None.

    Raises:
        None.
    """
    name = encoding if encoding in ("br", "gzip", "zstd") else "identity"
    _COMPRESSED.labels(name, "input").inc(raw)
    _COMPRESSED.labels(name, "output").inc(encoded)
    _LATENCY.labels("compress_" + name).observe(elapsed_seconds)


def snapshot():
    """Copy worker counters and gauges without exposing request contents.

    Args:
        None.

    Returns:
        dict: Current measurements in seconds, counts and bytes.

    Raises:
        None.
    """
    return {
        sample.name.removeprefix("lattice_"): sample.value
        for family in REGISTRY.collect()
        for sample in family.samples
        if not sample.labels and not sample.name.endswith("_created")
    }


@asynccontextmanager
async def monitor_loop():
    """Sample loop delay once per second until the application releases its resources.

    Args:
        None.

    Returns:
        AsyncIterator: Lifespan scope owning the background sampler.

    Raises:
        None.
    """

    async def sample():
        """Measure scheduling delays against the loop clock.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        loop = asyncio.get_running_loop()
        while True:
            expected = loop.time() + 1
            await asyncio.sleep(1)
            lag = max(0.0, loop.time() - expected)
            _LAG.set(lag)
            _LATENCY.labels("event_loop_lag").observe(lag)

    sampler = asyncio.create_task(sample(), name="event-loop-lag")
    try:
        yield
    finally:
        sampler.cancel()
        with suppress(asyncio.CancelledError):
            await sampler


class RequestBudget(IPerformanceUtility):
    """Admit requests without queueing and bound time to the first read response.

    Attributes:
        maximum (int): Hard per-worker limit.
        limit (int): Working admission limit.
        active (int): Slots held through response completion.
        deadline (float): Read deadline in seconds, or zero to disable.
        target (float): Adaptive latency target in seconds, or zero for fixed admission.

    Methods:
        acquire() (bool): Reserve one active slot without blocking.
        release() (None): Give back an active slot.
        dispatch(app, scope, receive, send, on_timeout) (None): Trace one admitted operation and apply a deadline.

    Example:
        >>> from utilities.performance import RequestBudget
        >>> RequestBudget(4).limit
        4
    """

    def __init__(self, maximum, deadline=30, target_ms=0):
        """Configure a hard cap and an optional adaptive limit.

        Args:
            maximum (int): Hard limit on in-flight requests.
            deadline (int): Maximum seconds to response headers for safe reads.
            target_ms (int): Desired mean read latency in milliseconds.

        Returns:
            None.

        Raises:
            ValueError: Invalid bound.
        """
        if type(maximum) is not int or maximum < 1:
            raise ValueError("Maximum admission must be a positive integer")
        if type(deadline) is not int or not 0 <= deadline <= 3600:
            raise ValueError("HTTP_READ_TIMEOUT_SECONDS must be 0–3600")
        if type(target_ms) is not int or not 0 <= target_ms <= 60000:
            raise ValueError("HTTP_ADAPTIVE_TARGET_MS must be 0–60000")
        self.maximum = self.limit = maximum
        self.active = self._samples = 0
        self._total = 0.0
        self.deadline = deadline
        self.target = target_ms / 1000
        self._lock = Lock()
        _LIMIT.set(maximum)

    def acquire(self):
        """Reserve a slot immediately or shed excess work.

        Args:
            None.

        Returns:
            bool: Whether this caller owns a slot.

        Raises:
            None.
        """
        with self._lock:
            if self.active >= self.limit:
                return False
            self.active += 1
            return True

    def release(self):
        """Return the slot after all response work, including streaming.

        Args:
            None.

        Returns:
            None.

        Raises:
            ValueError: A slot was returned twice.
        """
        with self._lock:
            if not self.active:
                raise ValueError("No request slot is held")
            self.active -= 1

    def _observe(self, elapsed):
        """Use additive increase and multiplicative decrease over 32 completed reads.

        Args:
            elapsed (float): Time to the response headers in seconds.

        Returns:
            None.

        Raises:
            None.
        """
        with self._lock:
            self._total += elapsed
            self._samples += 1
            if self._samples == 32:
                mean = self._total / self._samples
                if mean > self.target:
                    self.limit = max(1, self.limit * 4 // 5)
                elif mean < self.target * 0.8:
                    self.limit = min(self.maximum, self.limit + 1)
                _LIMIT.set(self.limit)
                self._samples = 0
                self._total = 0.0

    async def dispatch(self, app, scope, receive, send, on_timeout):
        """Cancel overdue reads before headers and pass cancellation through to async dependencies.

        Args:
            app (Callable): Admitted ASGI application.
            scope (dict): Request metadata.
            receive (Callable): ASGI receiver.
            send (Callable): ASGI sender.
            on_timeout (Callable): Send a correlated timeout response.

        Returns:
            None.

        Raises:
            TimeoutError: The application raised its own timeout.
        """
        method = scope.get("method")
        read = method in ("GET", "HEAD")
        started = time.perf_counter()
        timer = asyncio.timeout(self.deadline if read and self.deadline else None)
        responded = False
        parent = None
        if not trace.get_current_span().get_span_context().is_valid:
            carrier = {
                k.decode("ascii"): v.decode("latin1")
                for k, v in scope.get("headers", ())
                if k in (b"traceparent", b"tracestate")
            }
            parent = _PARENT.extract(carrier)
        with _TRACER.start_as_current_span(
            "http.request",
            context=parent,
            kind=trace.SpanKind.SERVER,
            record_exception=False,
            set_status_on_exception=False,
        ) as span:

            async def forward(message):
                """End the read deadline at the first header and preserve streaming.

                Args:
                    message (dict): Outgoing ASGI event.

                Returns:
                    None.

                Raises:
                    None.
                """
                nonlocal responded
                if message["type"] == "http.response.start":
                    responded = True
                    if timer.when() is not None and not timer.expired():
                        timer.reschedule(None)
                    status = message["status"]
                    span.set_attribute("http.response.status_code", status)
                    if status >= 500:
                        span.set_status(trace.StatusCode.ERROR)
                    if self.target and read and 200 <= status < 300:
                        self._observe(time.perf_counter() - started)
                await send(message)

            try:
                async with timer:
                    await app(scope, receive, forward)
            except TimeoutError:
                if not timer.expired() or responded:
                    raise
                _TIMEOUTS.inc()
                span.set_attribute("http.response.status_code", 504)
                span.set_status(trace.StatusCode.ERROR)
                if self.target:
                    self._observe(time.perf_counter() - started)
                await on_timeout()
            finally:
                _LATENCY.labels("admitted").observe(time.perf_counter() - started)
