import time
from collections.abc import Iterator
from contextlib import contextmanager

from startup import logger
from utilities.performance.abstraction import IPerformanceUtility


# Logs what took longer than it should. The name is written by us and holds no values.
class SlowCallUtility(IPerformanceUtility):
    @staticmethod
    @contextmanager
    def watch(name: str, seconds: float = 0.5) -> Iterator[None]:
        start = time.perf_counter()
        try:
            yield
        finally:
            took = time.perf_counter() - start
            if took >= seconds:
                logger.warning(f"Slow: {name} took {took * 1000:.0f} ms")

    @property
    def entity(self) -> str:
        return "SlowCallUtility"
