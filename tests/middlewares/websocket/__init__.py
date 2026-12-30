"""Expose the public interface of tests.middlewares.websocket.

Use this package to group the tests for websocket middlewares.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.middlewares.websocket.

Example:
    None.
"""

from tests.middlewares.websocket.abstraction import IWebSocketMiddlewareTest

__all__ = ["IWebSocketMiddlewareTest"]
