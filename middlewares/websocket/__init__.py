"""Expose the public interface of middlewares.websocket.

Import shared names from middlewares.websocket and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for middlewares.websocket.
    context.py: Apply web socket context policy to the request lifecycle.
    exception.py: Apply web socket exception policy to the request lifecycle.
    message.py: Apply web socket message policy to the request lifecycle.
    origin.py: Apply web socket origin policy to the request lifecycle.

Example:
    >>> from middlewares.websocket import WebSocketContextMiddleware
    >>> WebSocketContextMiddleware is not None
    True
"""

from middlewares.websocket.abstraction import IWebsocketMiddleware
from middlewares.websocket.context import WebSocketContextMiddleware
from middlewares.websocket.exception import WebSocketExceptionMiddleware
from middlewares.websocket.message import WebSocketMessageMiddleware
from middlewares.websocket.origin import WebSocketOriginMiddleware

__all__ = [
    "IWebsocketMiddleware",
    "WebSocketContextMiddleware",
    "WebSocketExceptionMiddleware",
    "WebSocketMessageMiddleware",
    "WebSocketOriginMiddleware",
]
