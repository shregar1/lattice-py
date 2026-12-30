"""Expose the public interface of tests.services.

Use this package to group the tests for services.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.services.

Example:
    None.
"""

from tests.services.abstraction import IServiceTest

__all__ = ["IServiceTest"]
