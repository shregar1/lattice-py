"""Expose the public interface of tests.utilities.

Use this package to group the tests for utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.
    test_wrk.py: Test local wrk preflight and execution.
    test_wrk_metrics.py: Test wrk latency reporting and failure detection.
    test_local_cache.py: Verify TTL, eviction and coalescing.
    test_performance.py: Verify read deadlines, admission and worker measurements.

Example:
    None.
"""

from tests.utilities.abstraction import IUtilityTest

__all__ = ["IUtilityTest"]
