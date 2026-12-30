"""Expose the public interface of tests.controllers.api.v1.

Use this package to group the tests for controllers.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.controllers.api.v1.

Example:
    None.
"""

from tests.controllers.api.v1.abstraction import IV1ControllerTest

__all__ = ["IV1ControllerTest"]
