"""Expose the public interface of middlewares.access.

Import shared names from middlewares.access and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for middlewares.access.
    agent.py: Apply agent access policy to the request lifecycle.
    blacklist.py: Apply blacklist policy to the request lifecycle.
    rate_limit.py: Apply rate limit policy to the request lifecycle.
    whitelist.py: Apply whitelist policy to the request lifecycle.

Example:
    >>> from middlewares.access import AgentAccessMiddleware
    >>> AgentAccessMiddleware is not None
    True
"""

from middlewares.access.abstraction import IAccessMiddleware
from middlewares.access.agent import AgentAccessMiddleware
from middlewares.access.blacklist import BlacklistMiddleware
from middlewares.access.rate_limit import RateLimitMiddleware
from middlewares.access.whitelist import WhitelistMiddleware

__all__ = [
    "AgentAccessMiddleware",
    "BlacklistMiddleware",
    "IAccessMiddleware",
    "RateLimitMiddleware",
    "WhitelistMiddleware",
]
