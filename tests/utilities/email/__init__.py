"""Expose the public interface of tests.utilities.email.

Use this package to group the tests for email utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.email.

Example:
    None.
"""

from tests.utilities.email.abstraction import IEmailUtilityTest

__all__ = ["IEmailUtilityTest"]
