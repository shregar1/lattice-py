"""Expose the public interface of tests.controllers.

Use this package to group the tests for controllers.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.controllers.

Example:
    None.
"""

from tests.controllers.abstraction import IControllerTest

__all__ = ["IControllerTest"]
