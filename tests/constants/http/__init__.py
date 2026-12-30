"""Expose the public interface of tests.constants.http.

Use this package to group the tests for http constants.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.constants.http.

Example:
    None.
"""

from tests.constants.http.abstraction import IHTTPConstantTest

__all__ = ["IHTTPConstantTest"]
