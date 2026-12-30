"""Expose the public interface of tests.utilities.request.

Use this package to group the tests for request utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.request.

Example:
    None.
"""

from tests.utilities.request.abstraction import IRequestUtilityTest

__all__ = ["IRequestUtilityTest"]
