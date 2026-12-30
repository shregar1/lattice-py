"""Expose the public interface of tests.dtos.middleware.rate_limit.

Use this package to group the tests for rate limit middleware dtos.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.dtos.middleware.rate_limit.

Example:
    None.
"""

from tests.dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTOTest

__all__ = ["IRateLimitMiddlewareDTOTest"]
