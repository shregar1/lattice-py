"""Expose the public interface of tests.dtos.configuration.

Use this package to group the tests for configuration dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.configuration.

Example:
    None.
"""

from tests.dtos.configuration.abstraction import IConfigurationDTOTest

__all__ = ["IConfigurationDTOTest"]
