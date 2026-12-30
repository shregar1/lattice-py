"""Expose the public interface of tests.exceptions.api.security.

Use this package to group the tests for security exceptions.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.exceptions.api.security.

Example:
    None.
"""

from tests.exceptions.api.security.abstraction import ISecurityExceptionTest

__all__ = ["ISecurityExceptionTest"]
