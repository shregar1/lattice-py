"""Expose the public interface of tests.configurations.auth.

Use this package to group the tests for auth configurations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.configurations.auth.

Example:
    None.
"""

from tests.configurations.auth.abstraction import IAuthConfigurationTest

__all__ = ["IAuthConfigurationTest"]
