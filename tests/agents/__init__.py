"""Expose the public interface of tests.agents.

Use this package to group the tests for agents.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.agents.

Example:
    None.
"""

from tests.agents.abstraction import IAgentTest

__all__ = ["IAgentTest"]
