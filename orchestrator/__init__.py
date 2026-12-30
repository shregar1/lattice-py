"""Expose the public interface of orchestrator.

Import shared names from orchestrator and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for orchestrator.
    readiness.py: Coordinate the services needed for readiness.

Example:
    >>> from orchestrator import IOrchestrator
    >>> IOrchestrator is not None
    True
"""

from orchestrator.abstraction import IOrchestrator

__all__ = ["IOrchestrator"]
