"""Expose the public interface of dtos.agent.

Import shared names from dtos.agent and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.agent.

Example:
    >>> from dtos.agent import IAgentDTO
    >>> IAgentDTO is not None
    True
"""

from dtos.agent.abstraction import IAgentDTO

__all__ = ["IAgentDTO"]
