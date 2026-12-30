"""Expose the public interface of tests.controllers.health.

Use this package to group the tests for health controllers.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.controllers.health.

Example:
    None.
"""

from tests.controllers.health.abstraction import IHealthControllerTest

__all__ = ["IHealthControllerTest"]
