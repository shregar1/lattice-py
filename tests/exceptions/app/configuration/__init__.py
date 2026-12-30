"""Expose the public interface of tests.exceptions.app.configuration.

Use this package to group the tests for configuration app exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.app.configuration.

Example:
    None.
"""

from tests.exceptions.app.configuration.abstraction import IConfigurationExceptionTest

__all__ = ["IConfigurationExceptionTest"]
