"""Compatibility spelling for request-context consumers.

This module supports the abstrction request context middleware package.

Class:
    None.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.request_context.abstrction import RequestContext
    >>> RequestContext is not None
    True
"""

from dtos.middleware.request_context.abstraction import RequestContext

__all__ = ["RequestContext"]
