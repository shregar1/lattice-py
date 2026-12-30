"""Expose the public interface of tests.orchestrator.api.v1.

Use this package to group the tests for orchestrator.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.orchestrator.api.v1.

Example:
    None.
"""

from tests.orchestrator.api.v1.abstraction import IV1OrchestratorTest

__all__ = ["IV1OrchestratorTest"]
