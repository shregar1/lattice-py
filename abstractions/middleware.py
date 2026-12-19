from abc import ABC, abstractmethod
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from abstractions.abstraction import ILayer


class MiddlewareLayer(BaseHTTPMiddleware, ILayer, ABC):
    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        BaseHTTPMiddleware.__init__(self, app)
        ILayer.__init__(self, *args, **kwargs)

    @abstractmethod
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        pass

    @property
    @abstractmethod
    def entity(self) -> str:
        pass
