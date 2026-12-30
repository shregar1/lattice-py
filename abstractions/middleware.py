from abc import ABC
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from abstractions.abstraction import ILayer


class MiddlewareLayer(BaseHTTPMiddleware, ILayer, ABC):
    """HTTP middleware implements dispatch. Streaming and WebSocket middleware own __call__."""

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        BaseHTTPMiddleware.__init__(self, app)
        ILayer.__init__(self, *args, **kwargs)
