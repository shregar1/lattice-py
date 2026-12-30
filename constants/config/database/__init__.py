"""Expose the public interface of constants.config.database.

Import shared names from constants.config.database and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.config.database.

Example:
    >>> from constants.config.database import IDatabaseConfigurationConstant
    >>> IDatabaseConfigurationConstant is not None
    True
"""

from constants.config.database.abstraction import IDatabaseConfigurationConstant

__all__ = ["IDatabaseConfigurationConstant"]
