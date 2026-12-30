"""Expose the public interface of controllers.health.

Import shared names from controllers.health and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for controllers.health.
    metrics.py: One process per scrape target. No URL, identity or user-provided labels.
    routes.py: Provide routes health controllers operations.

Example:
    >>> from controllers.health import IHealthController
    >>> IHealthController is not None
    True
"""

from controllers.health.abstraction import IHealthController

__all__ = ["IHealthController"]
