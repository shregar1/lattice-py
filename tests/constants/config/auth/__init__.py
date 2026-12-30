"""Expose the public interface of tests.constants.config.auth.

Use this package to group the tests for auth config constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.config.auth.

Example:
    None.
"""

from tests.constants.config.auth.abstraction import IAuthConstantTest

__all__ = ["IAuthConstantTest"]
