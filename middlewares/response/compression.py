"""Apply compression policy to the request lifecycle.

Import CompressionMiddleware from middlewares.response.compression. Install the middleware through the application middleware factory.

Class:
    CompressionMiddleware: Apply compression policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.response.compression import CompressionMiddleware
    >>> from inspect import signature
    >>> 'values' in signature(CompressionMiddleware.accepts).parameters
    True
"""

from typing import Any

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.encoding.content_encoding import ContentEncoding
from constants.http.header import HTTPHeader
from constants.middleware.compression import Compression
from middlewares.response.abstraction import IResponseMiddleware
from utilities.compression import BrotliUtility


# Sends larger text answers in Brotli to clients that accept it. A streamed answer is left alone,
# so that each part of it still arrives at once.
class CompressionMiddleware(IResponseMiddleware):
    """Apply compression policy to the request lifecycle.

    Attributes:
        app (ASGIApp): Application that owns the request lifecycle.

    Methods:
        accepts(values) (bool): Return accepts for CompressionMiddleware.

    Example:
        >>> from middlewares.response.compression import CompressionMiddleware
        >>> from inspect import signature
        >>> 'values' in signature(CompressionMiddleware.accepts).parameters
        True
    """

    def __init__(self, app: ASGIApp, *args: Any, **kwargs: Any) -> None:
        """Initialize CompressionMiddleware with app, args, kwargs.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply compression to the ASGI exchange.

        Args:
            scope (Scope): Context shared for this operation.
            receive (Receive): Callback that reads the next ASGI event.
            send (Send): Callback that forwards an outgoing ASGI event.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        accepted = self.accepts(Headers(scope=scope).getlist(HTTPHeader.ACCEPT_ENCODING))
        # Held back, because the headers depend on the body that follows.
        start: Message | None = None

        async def compressed_send(message: Message) -> None:
            """Process compressed send.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            nonlocal start
            if message["type"] == "http.response.start":
                message = {**message, "headers": list(message.get("headers", []))}
                headers = MutableHeaders(raw=message["headers"])
                if not self._is_compressible(message["status"], headers):
                    await send(message)
                    return
                # A cache must keep one copy for each encoding.
                headers.add_vary_header("Accept-Encoding")
                if accepted:
                    start = message
                else:
                    await send(message)
                return
            if start is not None:
                head, start = start, None
                if message["type"] == "http.response.body" and not message.get("more_body", False):
                    message = await self._compress(head, message)
                await send(head)
            await send(message)

        await self.app(scope, receive, compressed_send)

    # "br" must be named, and "br;q=0" refuses it.
    @staticmethod
    def accepts(values: list[str]) -> bool:
        """Return accepts for CompressionMiddleware.

        Args:
            values (list[str]): Values.

        Returns:
            bool: Whether the accepts check succeeds.

        Raises:
            None.
        """
        for choice in ",".join(values).lower().split(","):
            name, *options = (part.strip() for part in choice.split(";"))
            if name != ContentEncoding.BR:
                continue
            for option in options:
                key, _, weight = option.partition("=")
                if key.strip() == "q":
                    try:
                        return float(weight) > 0
                    except ValueError:
                        return False
            return True
        return False

    @staticmethod
    def _is_compressible(status: int, headers: Headers) -> bool:
        """Return is compressible for CompressionMiddleware.

        Args:
            status (int): Outcome or current state of the operation.
            headers (Headers): Header values for the exchange.

        Returns:
            bool: Whether the is compressible check succeeds.

        Raises:
            None.
        """
        kind = headers.get(HTTPHeader.CONTENT_TYPE, "").partition(";")[0].strip().lower()
        return (
            # Part of a file is counted in the bytes of the file as it is.
            status not in Compression.SKIPPED_STATUSES
            and HTTPHeader.CONTENT_ENCODING not in headers
            # The size of a compressed secret can give it away. These answers carry new sessions.
            and HTTPHeader.SET_COOKIE not in headers
            and "no-transform" not in headers.get(HTTPHeader.CACHE_CONTROL, "").lower()
            and kind not in Compression.STREAMED_TYPES
            and (kind.startswith("text/") or kind.endswith(Compression.TEXT_ENDINGS))
        )

    @staticmethod
    async def _compress(head: Message, message: Message) -> Message:
        """Compress compression middleware.

        Args:
            head (Message): Head.
            message (Message): Message associated with the operation.

        Returns:
            Message: Compress result for CompressionMiddleware.

        Raises:
            None.
        """
        body = message.get("body", b"")
        if len(body) < Compression.MINIMUM_BYTES:
            return message
        smaller = await BrotliUtility.compress(body)
        if len(smaller) >= len(body):
            return message
        headers = MutableHeaders(raw=head["headers"])
        headers[HTTPHeader.CONTENT_ENCODING] = ContentEncoding.BR
        headers[HTTPHeader.CONTENT_LENGTH] = str(len(smaller))
        # A strong ETag promises the same bytes, and these differ from the plain answer.
        etag = headers.get(HTTPHeader.ETAG)
        if etag and not etag.startswith("W/"):
            headers[HTTPHeader.ETAG] = f"W/{etag}"
        return {**message, "body": smaller}
