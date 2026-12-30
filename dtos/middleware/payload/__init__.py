"""Expose the public interface of dtos.middleware.payload.

Import shared names from dtos.middleware.payload and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.middleware.payload.
    size.py: Represent payload size data exchanged between layers.

Example:
    >>> from dtos.middleware.payload import PayloadSizeDTO
    >>> PayloadSizeDTO is not None
    True
"""

from dtos.middleware.payload.abstraction import IPayloadMiddlewareDTO
from dtos.middleware.payload.size import PayloadSizeDTO

__all__ = ["IPayloadMiddlewareDTO", "PayloadSizeDTO"]
