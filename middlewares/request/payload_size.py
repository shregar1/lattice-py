"""Define payload size request middlewares types.

Import PayloadRejected, BodyCounter, MultipartCounter from middlewares.request.payload_size. Install the middleware through the application middleware factory.

Class:
    PayloadRejected: Define payload rejected behavior for Exception.
    BodyCounter: Define body counter for payload size.
    MultipartCounter: Define multipart counter behavior for BodyCounter.
    PayloadSizeMiddleware: Apply payload size policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.request.payload_size import PayloadRejected
    >>> from inspect import signature
    >>> 'what' in signature(PayloadRejected.too_large).parameters
    True
"""

from collections.abc import Sequence
from typing import Any

from python_multipart.exceptions import FormParserError
from python_multipart.multipart import MultipartParser, parse_options_header
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from constants.exception import ExceptionKey, ExceptionMessage
from constants.http import HTTPMethod, HTTPStatus
from constants.layer.utility import Utility
from constants.middleware import PayloadSize
from dependencies.dto import dto_type
from dependencies.utility import UtilityDependency
from dtos.middleware import APIDTO, PayloadSizeDTO
from middlewares.request.abstraction import IRequestMiddleware
from utilities.request.client import route_path
from utilities.request.response import error_response
from utilities.security.request_framing import RequestFramingUtility


class PayloadRejected(Exception):
    """Define payload rejected behavior for Exception.

    Attributes:
        status_code (int): HTTP status sent to the caller.
        key (str): Lookup key for the requested entry.
        message (str): Message associated with the operation.

    Methods:
        too_large(what, limit) ('PayloadRejected'): Return too large for PayloadRejected.
        too_small(what, limit) ('PayloadRejected'): Return too small for PayloadRejected.
        size(limit) (str): Return size for PayloadRejected.

    Example:
        >>> from middlewares.request.payload_size import PayloadRejected
        >>> from inspect import signature
        >>> 'what' in signature(PayloadRejected.too_large).parameters
        True
    """

    def __init__(self, status_code: int, key: str, message: str) -> None:
        """Initialize PayloadRejected with status_code, key, message.

        Args:
            status_code (int): HTTP status sent to the caller.
            key (str): Lookup key for the requested entry.
            message (str): Message associated with the operation.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(message)
        self.status_code = status_code
        self.key = key
        self.message = message

    @classmethod
    def too_large(cls, what: str, limit: int) -> "PayloadRejected":
        """Return too large for PayloadRejected.

        Args:
            what (str): What.
            limit (int): Upper bound enforced by the operation.

        Returns:
            'PayloadRejected': Too large result for PayloadRejected.

        Raises:
            None.
        """
        return cls(413, "PAYLOAD_TOO_LARGE", f"{what} cannot be more than {cls.size(limit)}")

    @classmethod
    def too_small(cls, what: str, limit: int) -> "PayloadRejected":
        """Return too small for PayloadRejected.

        Args:
            what (str): What.
            limit (int): Upper bound enforced by the operation.

        Returns:
            'PayloadRejected': Too small result for PayloadRejected.

        Raises:
            None.
        """
        return cls(400, "PAYLOAD_TOO_SMALL", f"{what} must be at least {cls.size(limit)}")

    @staticmethod
    def size(limit: int) -> str:
        """Return size for PayloadRejected.

        Args:
            limit (int): Upper bound enforced by the operation.

        Returns:
            str: Size result for PayloadRejected.

        Raises:
            None.
        """
        for unit, name in ((PayloadSize.MB, "MB"), (PayloadSize.KB, "KB")):
            if limit >= unit and limit % unit == 0:
                return f"{limit // unit} {name}"
        return f"{limit} bytes"


class BodyCounter:
    """Define body counter for payload size.

    Attributes:
        what (str): What.
        minimum (int): Minimum.
        maximum (int): Maximum.
        total (int): Total.

    Methods:
        declared(size) (None): Process declared for BodyCounter.
        add(chunk) (None): Add body counter.
        finish() (None): Finish body counter.

    Example:
        >>> from middlewares.request.payload_size import BodyCounter
        >>> from inspect import signature
        >>> 'size' in signature(BodyCounter.declared).parameters
        True
    """

    def __init__(self, what: str, minimum: int, maximum: int) -> None:
        """Initialize BodyCounter with what, minimum, maximum.

        Args:
            what (str): What.
            minimum (int): Minimum.
            maximum (int): Maximum.

        Returns:
            None.

        Raises:
            None.
        """
        self.what = what
        self.minimum = minimum
        self.maximum = maximum
        self.total = 0

    def declared(self, size: int) -> None:
        """Process declared for BodyCounter.

        Args:
            size (int): Number of units to process.

        Returns:
            None.

        Raises:
            None.
        """
        if size > self.maximum:
            raise PayloadRejected.too_large(self.what, self.maximum)
        if size < self.minimum:
            raise PayloadRejected.too_small(self.what, self.minimum)

    def add(self, chunk: bytes) -> None:
        """Add body counter.

        Args:
            chunk (bytes): Chunk.

        Returns:
            None.

        Raises:
            None.
        """
        self.total += len(chunk)
        if self.total > self.maximum:
            raise PayloadRejected.too_large(self.what, self.maximum)

    def finish(self) -> None:
        """Finish body counter.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self.total < self.minimum:
            raise PayloadRejected.too_small(self.what, self.minimum)


class MultipartCounter(BodyCounter):
    """Define multipart counter behavior for BodyCounter.

    Attributes:
        limits (PayloadSizeDTO): Limits.
        files (int): Files.
        malformed (bool): Malformed.

    Methods:
        add(chunk) (None): Add multipart counter.
        finish() (None): Finish multipart counter.

    Example:
        >>> from middlewares.request.payload_size import MultipartCounter
        >>> from inspect import signature
        >>> 'chunk' in signature(MultipartCounter.add).parameters
        True
    """

    def __init__(self, limits: PayloadSizeDTO, boundary: bytes) -> None:
        """Initialize MultipartCounter with limits, boundary.

        Args:
            limits (PayloadSizeDTO): Limits.
            boundary (bytes): Boundary.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__("The upload", limits.min_upload_bytes, limits.max_upload_bytes)
        self.limits = limits
        self.files = 0
        self.malformed = False
        self._parser = MultipartParser(
            boundary,
            {
                "on_part_begin": self._part_begin,
                "on_header_field": self._header_name,
                "on_header_value": self._header_value,
                "on_header_end": self._header_end,
                "on_headers_finished": self._headers_finished,
                "on_part_data": self._part_data,
                "on_part_end": self._part_end,
            },
        )

    def add(self, chunk: bytes) -> None:
        """Add multipart counter.

        Args:
            chunk (bytes): Chunk.

        Returns:
            None.

        Raises:
            None.
        """
        super().add(chunk)
        if chunk and not self.malformed:
            try:
                self._parser.write(chunk)
            except FormParserError:
                # The application reports a broken form itself. The total is still limited here.
                self.malformed = True

    def finish(self) -> None:
        """Finish multipart counter.

        Args:
            None.

        Returns:
            None.

        Raises:
            PayloadRejected: When not self.malformed and self.files < self.limits.min_files evaluates to true.
        """
        super().finish()
        if not self.malformed and self.files < self.limits.min_files:
            raise PayloadRejected(400, "TOO_FEW_FILES", f"Upload at least {self.limits.min_files} file(s)")

    def _part_begin(self) -> None:
        """Process part begin for MultipartCounter.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        self._name = b""
        self._value = b""
        self._filename: bytes | None = None
        self._size = 0

    def _header_name(self, data: bytes, start: int, end: int) -> None:
        """Process header name for MultipartCounter.

        Args:
            data (bytes): Input data for this operation.
            start (int): Start.
            end (int): End.

        Returns:
            None.

        Raises:
            None.
        """
        self._name += data[start:end]

    def _header_value(self, data: bytes, start: int, end: int) -> None:
        """Process header value for MultipartCounter.

        Args:
            data (bytes): Input data for this operation.
            start (int): Start.
            end (int): End.

        Returns:
            None.

        Raises:
            None.
        """
        self._value += data[start:end]

    def _header_end(self) -> None:
        """Process header end for MultipartCounter.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._name.lower() == b"content-disposition":
            self._filename = parse_options_header(self._value)[1].get(b"filename")
        self._name = b""
        self._value = b""

    def _headers_finished(self) -> None:
        # A file input left empty in a browser is sent with an empty name. It is not a file.
        """Process headers finished for MultipartCounter.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._filename:
            self._count_file()

    def _count_file(self) -> None:
        """Count file.

        Args:
            None.

        Returns:
            None.

        Raises:
            PayloadRejected: When self.files > self.limits.max_files evaluates to true.
        """
        self.files += 1
        if self.files > self.limits.max_files:
            raise PayloadRejected(
                413, "TOO_MANY_FILES", f"Upload no more than {self.limits.max_files} file(s)"
            )

    def _part_data(self, data: bytes, start: int, end: int) -> None:
        """Process part data for MultipartCounter.

        Args:
            data (bytes): Input data for this operation.
            start (int): Start.
            end (int): End.

        Returns:
            None.

        Raises:
            None.
        """
        if self._filename == b"" and self._size == 0 and end > start:
            self._count_file()
        self._size += end - start
        if self._filename is None:
            if self._size > self.limits.max_field_bytes:
                raise PayloadRejected.too_large("Each form field", self.limits.max_field_bytes)
        elif self._size > self.limits.max_file_bytes:
            raise PayloadRejected.too_large("Each file", self.limits.max_file_bytes)

    def _part_end(self) -> None:
        """Process part end for MultipartCounter.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if (
            (self._filename or self._size)
            and self._filename is not None
            and self._size < self.limits.min_file_bytes
        ):
            raise PayloadRejected.too_small("Each file", self.limits.min_file_bytes)


class PayloadSizeMiddleware(IRequestMiddleware):
    """Apply payload size policy to the request lifecycle.

    Attributes:
        BODY_METHODS (frozenset[str]): Named value for body methods.
        app (ASGIApp): Application that owns the request lifecycle.
        limits (Any): Limits.
        rules (tuple): Rules.

    Methods:
        limits_for(method, path) (PayloadSizeDTO): Return limits for for PayloadSizeMiddleware.

    Example:
        >>> from middlewares.request.payload_size import PayloadSizeMiddleware
        >>> hasattr(PayloadSizeMiddleware, "BODY_METHODS")
        True
    """

    BODY_METHODS: frozenset[str] = frozenset({HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH})

    def __init__(
        self,
        app: ASGIApp,
        limits: PayloadSizeDTO | None = None,
        rules: Sequence[APIDTO] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize PayloadSizeMiddleware.

        Args:
            app (ASGIApp): Application that owns the request lifecycle.
            limits (PayloadSizeDTO | None): Limits.
            rules (Sequence[APIDTO] | None): Rules.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        self.app = app
        self.limits = PayloadSize.GLOBAL.merge(limits or self._environment_limits())
        self.rules = tuple(PayloadSize.RULES if rules is None else rules)
        for rule in self.rules:
            # Merged once here so that a wrong rule stops the application from starting.
            self.limits.merge(rule.size)

    @staticmethod
    def _environment_limits() -> PayloadSizeDTO:
        """Return environment limits for PayloadSizeMiddleware.

        Args:
            None.

        Returns:
            PayloadSizeDTO: Environment limits result for PayloadSizeMiddleware.

        Raises:
            None.
        """
        env = UtilityDependency(Utility.ENV).resolve()
        names = PayloadSizeDTO.model_fields
        return dto_type(PayloadSizeDTO)(**{name: env.get_int(f"PAYLOAD_{name.upper()}") for name in names})

    def limits_for(self, method: str, path: str) -> PayloadSizeDTO:
        """Return limits for for PayloadSizeMiddleware.

        Args:
            method (str): HTTP verb for the operation.
            path (str): Location of the target resource.

        Returns:
            PayloadSizeDTO: Limits returned to the caller.

        Raises:
            None.
        """
        limits = self.limits
        for rule in self.rules:
            if rule.matches(method, path):
                limits = limits.merge(rule.size)
        return limits

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply payload size to the ASGI exchange.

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

        started = False
        rejected: PayloadRejected | None = None

        async def counted_receive() -> Message:
            """Return counted receive.

            Args:
                None.

            Returns:
                Message: Message returned to the caller.

            Raises:
                None.
            """
            nonlocal rejected
            if rejected is not None:
                raise rejected
            message = await receive()
            if message["type"] == "http.request":
                try:
                    counter.add(message.get("body", b""))
                    if not message.get("more_body", False) and scope["method"] in self.BODY_METHODS:
                        counter.finish()
                except PayloadRejected as exc:
                    rejected = exc
                    raise
            return message

        async def guarded_send(message: Message) -> None:
            """Process guarded send.

            Args:
                message (Message): Message associated with the operation.

            Returns:
                None.

            Raises:
                None.
            """
            nonlocal started
            # The framework answers a failed body read with its own error. Ours replaces it.
            if rejected is not None and not started:
                return
            started = started or message["type"] == "http.response.start"
            await send(message)

        try:
            counter = self._check_head(scope)
            await self.app(scope, counted_receive, guarded_send)
        except PayloadRejected as exc:
            rejected = rejected or exc
            if started:
                raise
        except Exception:
            if rejected is None or started:
                raise
        if rejected is not None and not started:
            response = error_response(rejected.status_code, rejected.key, rejected.message)
            await response(scope, receive, send)

    def _check_head(self, scope: Scope) -> BodyCounter:
        """Check head.

        Args:
            scope (Scope): Context shared for this operation.

        Returns:
            BodyCounter: Check head result for PayloadSizeMiddleware.

        Raises:
            PayloadRejected: When url_bytes > limits.max_url_bytes evaluates to true. The operation reports payload rejected. When problem evaluates to true.
        """
        method = scope["method"]
        limits = self.limits_for(method, route_path(scope))
        url_bytes = len(scope.get("raw_path") or scope["path"].encode()) + len(scope["query_string"])
        if url_bytes > limits.max_url_bytes:
            raise PayloadRejected(414, "URL_TOO_LONG", "The URL is too long")
        if sum(len(name) + len(value) for name, value in scope["headers"]) > limits.max_header_bytes:
            raise PayloadRejected(431, "HEADERS_TOO_LARGE", "The request headers are too large")

        if scope.get("http_version", "1.1").startswith("1"):
            problem = RequestFramingUtility.problem(scope["headers"])
            if problem:
                raise PayloadRejected(400, "BAD_REQUEST_FRAMING", problem)
        headers = Headers(scope=scope)
        counter = self._counter(headers.get("content-type", ""), limits)
        length = headers.get("content-length", "")
        if length.isdigit():
            size = int(length)
        elif "transfer-encoding" in headers or not scope.get("http_version", "1.1").startswith("1"):
            return counter
        else:
            size = 0
        if size or method in self.BODY_METHODS:
            counter.declared(size)
        return counter

    @staticmethod
    def _counter(content_type: str, limits: PayloadSizeDTO) -> BodyCounter:
        """Return counter for PayloadSizeMiddleware.

        Args:
            content_type (str): Media type of the payload.
            limits (PayloadSizeDTO): Limits.

        Returns:
            BodyCounter: Counter result for PayloadSizeMiddleware.

        Raises:
            PayloadRejected: When the underlying operation raises FormParserError.
        """
        kind, options = parse_options_header(content_type)
        if kind == b"multipart/form-data" and options.get(b"boundary"):
            try:
                return MultipartCounter(limits, options[b"boundary"])
            except FormParserError as error:
                raise PayloadRejected(
                    HTTPStatus.BAD_REQUEST,
                    ExceptionKey.BAD_INPUT,
                    ExceptionMessage.MULTIPART_BOUNDARY_TOO_LONG,
                ) from error
        if kind.startswith(b"multipart/"):
            return BodyCounter("The upload", limits.min_upload_bytes, limits.max_upload_bytes)
        is_text = (
            not kind
            or kind.startswith(b"text/")
            or kind.endswith((b"/json", b"+json", b"/xml", b"+xml"))
            or kind == b"application/x-www-form-urlencoded"
        )
        if is_text:
            return BodyCounter("The request body", limits.min_body_bytes, limits.max_body_bytes)
        return BodyCounter("The file", limits.min_file_bytes, limits.max_file_bytes)
