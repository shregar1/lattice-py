"""Define the common interface for tests.middlewares.websocket.

Use this module when assembling fixtures and test helpers for websocket middlewares.

Class:
    IWebSocketMiddlewareTest: Define the shared web socket middleware test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.middlewares.abstraction import IMiddlewareTest


class IWebSocketMiddlewareTest(IMiddlewareTest):
    """Define the shared web socket middleware test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
