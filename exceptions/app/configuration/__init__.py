"""Expose the public interface of exceptions.app.configuration.

Import shared names from exceptions.app.configuration and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for exceptions.app.configuration.

Example:
    >>> from exceptions.app.configuration import IConfigurationException
    >>> IConfigurationException is not None
    True
"""

from exceptions.app.configuration.abstraction import IConfigurationException

__all__ = ["IConfigurationException"]
