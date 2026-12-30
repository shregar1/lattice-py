import time
from collections import deque
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.middleware.websocket import WebSocketClose, WebSocketLimit
from dtos.middleware import RateLimitDTO
from middlewares.websocket.abstraction import IWebsocketMiddleware


class WebSocketMessageMiddleware(IWebsocketMiddleware):
    def __init__(
        self,
        app: ASGIApp,
        max_message_bytes: int = WebSocketLimit.MAX_MESSAGE_BYTES,
        messages: RateLimitDTO = WebSocketLimit.MESSAGES,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        self.app = app
        self.max_message_bytes = max_message_bytes
        self.messages = messages

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket":
            await self.app(scope, receive, send)
            return
        received: deque[float] = deque()
        closed: int | None = None

        async def limited_receive() -> Message:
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
            if closed is None:
                await send(message)

        await self.app(scope, limited_receive, open_send)

    def _refusal(self, message: Message, received: deque[float]) -> tuple[int, str] | None:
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
