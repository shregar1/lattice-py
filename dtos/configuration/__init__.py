"""Expose the public interface of dtos.configuration.

Import shared names from dtos.configuration and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.configuration.

Example:
    >>> from dtos.configuration import IConfigurationDTO
    >>> IConfigurationDTO is not None
    True
"""

from dtos.configuration.abstraction import IConfigurationDTO

__all__ = ["IConfigurationDTO"]
