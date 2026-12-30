"""Expose the public interface of orchestrator.api.v1.

Import shared names from orchestrator.api.v1 and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for orchestrator.api.v1.
    metadata.py: Coordinate the services needed for metadata.
    upload.py: Coordinate the services needed for upload.

Example:
    >>> from orchestrator.api.v1 import IV1Orchestrator
    >>> IV1Orchestrator is not None
    True
"""

from orchestrator.api.v1.abstraction import IV1Orchestrator

__all__ = ["IV1Orchestrator"]
