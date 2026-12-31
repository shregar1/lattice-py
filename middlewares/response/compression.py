"""Negotiate HTTP compression for eligible buffered read responses.

Install CompressionMiddleware with the application's payload compression utility.

Class:
    CompressionMiddleware: Select an encoding without buffering streams or rewriting protected responses.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.response.compression import CompressionMiddleware
    >>> CompressionMiddleware.accepts(["gzip"])
    True
"""

from typing import Any

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.http.header import HTTPHeader
from constants.layer.utility import Utility
from constants.middleware.compression import Compression
from dependencies.utility import UtilityDependency
from middlewares.response.abstraction import IResponseMiddleware


class CompressionMiddleware(IResponseMiddleware):
    """Compress a complete response only when the client accepts its encoding.

    Attributes:
        app (ASGIApp): Downstream application.
        compressor (Any): Configured utility with a stable list of server codecs.

    Methods:
        accepts(values) (bool): Check whether the default policy would choose compression.

    Example:
        >>> from middlewares.response.compression import CompressionMiddleware
        >>> CompressionMiddleware.accepts(["br;q=0"])
        False
    """

    def __init__(self, app: ASGIApp, *, compressor: Any = None) -> None:
        """Bind the provider supplied by the middleware factory.

        Args:
            app (ASGIApp): Downstream application.
            compressor (Any): Application-specific compression policy.

        Returns:
            None.

        Raises:
            ValueError: An enabled codec is unavailable.
        """
        self.app = app
        self.compressor = compressor or UtilityDependency(Utility.PAYLOAD_COMPRESSION).resolve()

    @staticmethod
    def accepts(values: list[str]) -> bool:
        """Check the default policy without creating a middleware stack.

        Args:
            values (list[str]): All Accept-Encoding field values.

        Returns:
            bool: Whether a default compressor is acceptable.

        Raises:
            None.
        """
        return UtilityDependency(Utility.PAYLOAD_COMPRESSION).get_class().choose(values) is not None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Delay eligible response headers until the first body frame.

        Args:
            scope (Scope): Request metadata.
            receive (Receive): Downstream request reader.
            send (Send): Upstream response writer.

        Returns:
            None.

        Raises:
            None.
        """
        if scope["type"] != "http" or scope["method"] != "GET" or not self.compressor.providers:
            await self.app(scope, receive, send)
            return

        head: Message | None = None

        async def compressed_send(message: Message) -> None:
            """Forward streaming responses immediately and negotiate one-shot bodies.

            Args:
                message (Message): Next ASGI event.

            Returns:
                None.

            Raises:
                None.
            """
            nonlocal head
            if message["type"] == "http.response.start" and self._is_compressible(
                message["status"], Headers(raw=message.get("headers", []))
            ):
                head = {**message, "headers": list(message.get("headers", []))}
                return
            if head is not None:
                start, head = head, None
                if message["type"] == "http.response.body" and not message.get("more_body", False):
                    message = await self._compress(scope, start, message)
                await send(start)
            await send(message)

        await self.app(scope, receive, compressed_send)

    @staticmethod
    def _is_compressible(status: int, headers: Headers) -> bool:
        """Exclude encoded, sensitive, partial and streaming representations.

        Args:
            status (int): HTTP response status.
            headers (Headers): Downstream response headers.

        Returns:
            bool: Whether the response can participate in negotiation.

        Raises:
            None.
        """
        kind = headers.get(HTTPHeader.CONTENT_TYPE, "").partition(";")[0].strip().lower()
        return (
            status == 200
            and HTTPHeader.CONTENT_ENCODING not in headers
            and HTTPHeader.SET_COOKIE not in headers
            and "content-range" not in headers
            and "content-digest" not in headers
            and "content-md5" not in headers
            and not any(
                "no-transform" in value.lower() for value in headers.getlist(HTTPHeader.CACHE_CONTROL)
            )
            and kind not in Compression.STREAMED_TYPES
            and (kind.startswith("text/") or kind.endswith(Compression.TEXT_ENDINGS))
        )

    async def _compress(self, scope: Scope, head: Message, message: Message) -> Message:
        """Negotiate the representation and update its length and validator.

        Args:
            scope (Scope): Request metadata.
            head (Message): Pending response start.
            message (Message): Single body event.

        Returns:
            Message: Original or encoded body, or an empty 406 if no coding is acceptable.

        Raises:
            None.
        """
        headers = MutableHeaders(raw=head["headers"])
        vary = {name.strip().lower() for field in headers.getlist("vary") for name in field.split(",")}
        if "*" not in vary and "accept-encoding" not in vary:
            headers.append("vary", "Accept-Encoding")
        accept = Headers(scope=scope).getlist(HTTPHeader.ACCEPT_ENCODING)
        if not accept:
            return message
        result = await self.compressor.encode(message.get("body", b""), accept)
        if result is None:
            head["status"] = 406
            for key in (HTTPHeader.CONTENT_TYPE, HTTPHeader.ETAG):
                if key in headers:
                    del headers[key]
            headers[HTTPHeader.CONTENT_LENGTH] = "0"
            return {**message, "body": b""}
        encoded, encoding = result
        if encoding is None:
            return message
        headers[HTTPHeader.CONTENT_ENCODING] = encoding
        headers[HTTPHeader.CONTENT_LENGTH] = str(len(encoded))
        etag = headers.get(HTTPHeader.ETAG)
        if etag and not etag.startswith("W/"):
            headers[HTTPHeader.ETAG] = f"W/{etag}"
        return {**message, "body": encoded}
