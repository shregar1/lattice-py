"""Expose the public interface of tests.dtos.agent.

Use this package to group the tests for agent dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.agent.

Example:
    None.
"""

from tests.dtos.agent.abstraction import IAgentDTOTest

__all__ = ["IAgentDTOTest"]
