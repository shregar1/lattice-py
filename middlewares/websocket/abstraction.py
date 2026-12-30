"""Define the common interface for middlewares.websocket.

Extend IWebsocketMiddleware when adding implementations to middlewares.websocket.

Class:
    IWebsocketMiddleware: Define the shared websocket middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.websocket.abstraction import IWebsocketMiddleware
    >>> IWebsocketMiddleware.__name__
    'IWebsocketMiddleware'
"""

from middlewares.abstraction import IMiddleware


class IWebsocketMiddleware(IMiddleware):
    """Define the shared websocket middleware contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from middlewares.websocket.abstraction import IWebsocketMiddleware
        >>> IWebsocketMiddleware.__name__
        'IWebsocketMiddleware'
    """
