"""Expose the public interface of middlewares.auth.

Import shared names from middlewares.auth and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for middlewares.auth.
    jwt.py: Apply JWT authentication policy to the request lifecycle.

Example:
    >>> from middlewares.auth import JWTAuthenticationMiddleware
    >>> JWTAuthenticationMiddleware is not None
    True
"""

from middlewares.auth.abstraction import IAuthMiddleware
from middlewares.auth.jwt import JWTAuthenticationMiddleware

__all__ = [
    "IAuthMiddleware",
    "JWTAuthenticationMiddleware",
]
