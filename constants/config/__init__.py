"""Expose the public interface of constants.config.

Import shared names from constants.config and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for constants.config.

Example:
    >>> from constants.config import IConfigurationConstant
    >>> IConfigurationConstant is not None
    True
"""

from constants.config.abstraction import IConfigurationConstant

__all__ = ["IConfigurationConstant"]
