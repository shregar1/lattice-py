"""Provide websocket utilities operations.

Import refuse_websocket from utilities.websocket.

Class:
    None.

Method:
    refuse_websocket(response, scope, receive, send) (None): Refuse websocket.

Var:
    None.

Example:
    >>> from utilities.websocket import refuse_websocket
    >>> from inspect import signature
    >>> 'response' in signature(refuse_websocket).parameters
    True
"""

from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from constants.middleware.websocket import WebSocketClose


async def refuse_websocket(response: Response, scope: Scope, receive: Receive, send: Send) -> None:
    """Refuse websocket.

    Args:
        response (Response): Response sent to the caller.
        scope (Scope): Context shared for this operation.
        receive (Receive): Callback that reads the next ASGI event.
        send (Send): Callback that forwards an outgoing ASGI event.

    Returns:
        None.

    Raises:
        None.
    """
    if "websocket.http.response" in (scope.get("extensions") or {}):
        await response(scope, receive, send)
    else:
        await send({"type": "websocket.close", "code": WebSocketClose.POLICY_VIOLATION})
