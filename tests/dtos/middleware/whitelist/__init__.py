"""Expose the public interface of tests.dtos.middleware.whitelist.

Use this package to group the tests for whitelist middleware dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.middleware.whitelist.

Example:
    None.
"""

from tests.dtos.middleware.whitelist.abstraction import IWhitelistMiddlewareDTOTest

__all__ = ["IWhitelistMiddlewareDTOTest"]
