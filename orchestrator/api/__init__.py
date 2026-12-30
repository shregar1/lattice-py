"""Expose the public interface of orchestrator.api.

Import shared names from orchestrator.api and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for orchestrator.api.

Example:
    >>> from orchestrator.api import IAPIOrchestrator
    >>> IAPIOrchestrator is not None
    True
"""

from orchestrator.api.abstraction import IAPIOrchestrator

__all__ = ["IAPIOrchestrator"]
