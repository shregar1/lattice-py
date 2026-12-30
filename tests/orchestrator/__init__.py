"""Expose the public interface of tests.orchestrator.

Use this package to group the tests for orchestrator.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.orchestrator.

Example:
    None.
"""

from tests.orchestrator.abstraction import IOrchestratorTest

__all__ = ["IOrchestratorTest"]
