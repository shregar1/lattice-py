"""Expose the public interface of dtos.configuration.database.

Import shared names from dtos.configuration.database and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.configuration.database.

Example:
    >>> from dtos.configuration.database import IDatabaseConfigurationDTO
    >>> IDatabaseConfigurationDTO is not None
    True
"""

from dtos.configuration.database.abstraction import IDatabaseConfigurationDTO

__all__ = ["IDatabaseConfigurationDTO"]
