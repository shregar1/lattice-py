"""Apply web socket message policy to the request lifecycle.

Import WebSocketMessageMiddleware from middlewares.websocket.message. Install the middleware through the application middleware factory.

Class:
    WebSocketMessageMiddleware: Apply web socket message policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.websocket.message import WebSocketMessageMiddleware
    >>> from inspect import signature
    >>> 'app' in signature(WebSocketMessageMiddleware).parameters
    True
"""

import time
from collections import deque
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.middleware.websocket import WebSocketClose, WebSocketLimit
from dtos.middleware import RateLimitDTO
from middlewares.websocket.abstraction import IWebsocketMiddleware


class WebSocketMessageMiddleware(IWebsocketMiddleware):
    """Apply web socket message policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.
        max_message_bytes (int): Max message bytes.
        messages (RateLimitDTO): Messages.

    Methods:
        None.

    Example:
        >>> from middlewares.websocket.message import WebSocketMessageMiddleware
        >>> from inspect import signature
        >>> 'app' in signature(WebSocketMessageMiddleware).parameters
        True
    """

    def __init__(
        self,
        app: ASGIApp,
        max_message_bytes: int = WebSocketLimit.MAX_MESSAGE_BYTES,
        messages: RateLimitDTO = WebSocketLimit.MESSAGES,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize WebSocketMessageMiddleware.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            max_message_bytes (int): Max message bytes.
            messages (RateLimitDTO): Messages.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app
        self.max_message_bytes = max_message_bytes
        self.messages = messages

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply web socket message to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return
        received: deque[float] = deque()
        closed: int | None = None

        async def limited_receive() -> Message:
            """Return limited receive.

            Args:
                None.

            Returns:
                Message: Limited receive result.

            Raises:
                None.
            """
            nonlocal closed
            if closed is not None:
                return {"type": "websocket.disconnect", "code": closed}
            message = await receive()
            if message["type"] != "websocket.receive":
                return message
            refusal = self._refusal(message, received)
            if refusal is None:
                return message
            closed, reason = refusal
            await send({"type": "websocket.close", "code": closed, "reason": reason})
            # The handler sees an ordinary disconnect, so its cleanup still runs.
            return {"type": "websocket.disconnect", "code": closed, "reason": reason}

        async def open_send(message: Message) -> None:
            """Open send.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            if closed is None:
                await send(message)

        await self.app(scope, limited_receive, open_send)

    def _refusal(self, message: Message, received: deque[float]) -> tuple[int, str] | None:
        """Return refusal for WebSocketMessageMiddleware.

        Args:
            message (Message): Message associated with the operation.
            received (deque[float]): Received.

        Returns:
            tuple[int, str] | None: Refusal result for WebSocketMessageMiddleware.

        Raises:
            None.
        """
        size = len(message.get("bytes") or b"") or len((message.get("text") or "").encode())
        if size > self.max_message_bytes:
            return WebSocketClose.MESSAGE_TOO_BIG, "Message is too large"
        now = time.monotonic()
        while received and now - received[0] >= self.messages.window_seconds:
            received.popleft()
        if len(received) >= self.messages.requests:
            return WebSocketClose.POLICY_VIOLATION, "Too many messages"
        received.append(now)
        return None
