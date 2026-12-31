"""Expose the public interface of utilities.performance.

Import shared names from utilities.performance and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.performance.
    access_cache.py: Provide reusable access cache operations.
    batch_loader.py: Provide reusable batch loader operations.
    resilience.py: Apply bounded retries and circuit cooldowns for idempotent reads.
    runtime.py: Track runtime, compression and database measurements.
    slow_call.py: Provide reusable slow call operations.

Example:
    >>> from utilities.performance import AccessCacheUtility
    >>> AccessCacheUtility is not None
    True
"""

from utilities.performance.abstraction import IPerformanceUtility
from utilities.performance.access_cache import AccessCacheUtility
from utilities.performance.batch_loader import BatchLoaderUtility
from utilities.performance.resilience import ResilientReadUtility
from utilities.performance.runtime import RequestBudget, measure, monitor_loop, record_compression, snapshot
from utilities.performance.slow_call import SlowCallUtility

__all__ = [
    "AccessCacheUtility",
    "BatchLoaderUtility",
    "IPerformanceUtility",
    "RequestBudget",
    "ResilientReadUtility",
    "SlowCallUtility",
    "measure",
    "monitor_loop",
    "record_compression",
    "snapshot",
]
