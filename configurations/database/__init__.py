"""Expose the public interface of configurations.database.

Import shared names from configurations.database and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for configurations.database.

Example:
    >>> from configurations.database import IDatabaseConfiguration
    >>> IDatabaseConfiguration is not None
    True
"""

from configurations.database.abstraction import IDatabaseConfiguration

__all__ = ["IDatabaseConfiguration"]
