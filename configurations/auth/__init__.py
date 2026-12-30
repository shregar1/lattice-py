"""Expose the public interface of configurations.auth.

Import shared names from configurations.auth and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for configurations.auth.
    agent.py: Configure agent behavior.

Example:
    >>> from configurations.auth import AgentConfiguration
    >>> AgentConfiguration is not None
    True
"""

from configurations.auth.abstraction import IAuthConfiguration
from configurations.auth.agent import AgentConfiguration

__all__ = ["AgentConfiguration", "IAuthConfiguration"]
