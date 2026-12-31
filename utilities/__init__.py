"""Expose the public interface of utilities.

Import shared names from utilities and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.
    agent_tool.py: Provide reusable agent tool operations.
    blocking_io.py: Provide blocking io utilities operations.
    bytes.py: Provide reusable bytes operations.
    env.py: Provide reusable env operations.
    faker.py: Generate reproducible sample values for model fields and simulation requests.
    feature.py: Provide reusable feature operations.
    hmac.py: Issue and verify opaque device credentials independently of bearer authentication.
    log_identity.py: Process-scoped correlation. Deliberately rotate the key on restart.
    metrics.py: Per-worker counters with a bounded metric vocabulary and no request identifiers.
    urn.py: Provide reusable URN operations.
    validation.py: Provide reusable validation operations.
    webhook.py: Provide reusable webhook operations.
    websocket.py: Provide websocket utilities operations.
    wrk.py: Run bounded native wrk benchmarks on a local read-only route.
    wrk_metrics.py: Measure native wrk response latency and check the results.
    export.py: Write a projected relation using native streaming encoders.

Example:
    >>> from utilities import IUtility
    >>> IUtility is not None
    True
"""

from utilities.abstraction import IUtility

__all__ = ["IUtility"]
