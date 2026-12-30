"""Expose the public interface of tests.constants.config.

Use this package to group the tests for config constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.config.

Example:
    None.
"""

from tests.constants.config.abstraction import IConfigConstantTest

__all__ = ["IConfigConstantTest"]
