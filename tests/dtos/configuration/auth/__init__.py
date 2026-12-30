"""Expose the public interface of tests.dtos.configuration.auth.

Use this package to group the tests for auth configuration dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.configuration.auth.

Example:
    None.
"""

from tests.dtos.configuration.auth.abstraction import IAuthConfigurationDTOTest

__all__ = ["IAuthConfigurationDTOTest"]
