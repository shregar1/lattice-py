"""Expose the public interface of agents.

Import shared names from agents and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for agents.

Example:
    >>> from agents import IAgent
    >>> IAgent is not None
    True
"""

from agents.abstraction import IAgent

__all__ = ["IAgent"]
