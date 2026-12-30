"""Expose the public interface of constants.config.auth.

Import shared names from constants.config.auth and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.config.auth.
    agent.py: Define the supported values for agent config.

Example:
    >>> from constants.config.auth import AgentConfig
    >>> AgentConfig is not None
    True
"""

from constants.config.auth.abstraction import IAuthConfigurationConstant
from constants.config.auth.agent import AgentConfig

__all__ = ["AgentConfig", "IAuthConfigurationConstant"]
