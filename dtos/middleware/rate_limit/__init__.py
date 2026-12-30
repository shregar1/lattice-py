"""Expose the public interface of dtos.middleware.rate_limit.

Import shared names from dtos.middleware.rate_limit and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.middleware.rate_limit.
    limit.py: Represent rate limit data exchanged between layers.
    rule.py: Represent rate limit rule data exchanged between layers.

Example:
    >>> from dtos.middleware.rate_limit import RateLimitDTO
    >>> RateLimitDTO is not None
    True
"""

from dtos.middleware.rate_limit.abstraction import IRateLimitMiddlewareDTO
from dtos.middleware.rate_limit.limit import RateLimitDTO
from dtos.middleware.rate_limit.rule import RateLimitRuleDTO

__all__ = ["IRateLimitMiddlewareDTO", "RateLimitDTO", "RateLimitRuleDTO"]
