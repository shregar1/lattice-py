"""Expose the public interface of utilities.cache.

Import shared names from utilities.cache and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.cache.
    local.py: Coalesce and cache scoped immutable results.
    redis.py: Provide reusable redis operations.

Example:
    >>> from utilities.cache import ICacheUtility
    >>> ICacheUtility is not None
    True
"""

from utilities.cache.abstraction import ICacheUtility

__all__ = ["ICacheUtility"]
