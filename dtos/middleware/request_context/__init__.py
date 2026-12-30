"""Expose the public interface of dtos.middleware.request_context.

Import shared names from dtos.middleware.request_context and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.middleware.request_context.
    abstrction.py: Compatibility spelling for request-context consumers.
    post.py: Describe the fields carried by PostRequestContext.
    pre.py: Describe the fields carried by PreRequestContext.

Example:
    >>> from dtos.middleware.request_context import PostRequestContext
    >>> PostRequestContext is not None
    True
"""

from dtos.middleware.request_context.abstraction import RequestContext
from dtos.middleware.request_context.post import PostRequestContext
from dtos.middleware.request_context.pre import PreRequestContext

__all__ = ["PostRequestContext", "PreRequestContext", "RequestContext"]
