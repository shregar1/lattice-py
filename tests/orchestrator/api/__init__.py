"""Expose the public interface of tests.orchestrator.api.

Use this package to group the tests for orchestrator.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.orchestrator.api.

Example:
    None.
"""

from tests.orchestrator.api.abstraction import IAPIOrchestratorTest

__all__ = ["IAPIOrchestratorTest"]
