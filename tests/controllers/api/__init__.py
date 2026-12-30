"""Expose the public interface of tests.controllers.api.

Use this package to group the tests for controllers.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.controllers.api.

Example:
    None.
"""

from tests.controllers.api.abstraction import IAPIControllerTest

__all__ = ["IAPIControllerTest"]
