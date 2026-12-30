"""HTTP middleware implements dispatch. Streaming and WebSocket middleware own __call__.

Import MiddlewareLayer from abstractions.middleware.

Class:
    MiddlewareLayer: HTTP middleware implements dispatch. Streaming and WebSocket middleware own __call__.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.middleware import MiddlewareLayer
    >>> from inspect import signature
    >>> 'app' in signature(MiddlewareLayer).parameters
    True
"""

from abc import ABC
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from abstractions.abstraction import ILayer


class MiddlewareLayer(BaseHTTPMiddleware, ILayer, ABC):
    """HTTP middleware implements dispatch. Streaming and WebSocket middleware own __call__.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.middleware import MiddlewareLayer
        >>> from inspect import signature
        >>> 'app' in signature(MiddlewareLayer).parameters
        True
    """

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        """Initialize MiddlewareLayer with app, args, kwargs.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        BaseHTTPMiddleware.__init__(self, app)
        ILayer.__init__(self, *args, **kwargs)
