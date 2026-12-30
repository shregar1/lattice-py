"""Expose the public interface of dtos.configuration.auth.

Import shared names from dtos.configuration.auth and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.configuration.auth.
    agent.py: Define agent auth configuration types.

Example:
    >>> from dtos.configuration.auth import AgentConfigurationDTO
    >>> AgentConfigurationDTO is not None
    True
"""

from dtos.configuration.auth.abstraction import IAuthConfigurationDTO
from dtos.configuration.auth.agent import AgentConfigurationDTO, AgentCredentialDTO

__all__ = ["AgentConfigurationDTO", "AgentCredentialDTO", "IAuthConfigurationDTO"]
