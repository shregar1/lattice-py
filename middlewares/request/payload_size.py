import fnmatch
from dataclasses import dataclass, fields, replace
from typing import Any

from python_multipart.exceptions import FormParserError
from python_multipart.multipart import MultipartParser, parse_options_header
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from utilities.env import first_env
from utilities.response import error_response

KB = 1024
MB = 1024 * KB


@dataclass(frozen=True)
class PayloadLimits:
    # JSON, text and URL-encoded bodies.
    min_body_bytes: int = 0
    max_body_bytes: int = 1 * MB
    # Each file, whether it is part of a form or sent as the whole body.
    min_file_bytes: int = 0
    max_file_bytes: int = 10 * MB
    # Files in one multipart form.
    min_files: int = 0
    max_files: int = 10
    # A whole multipart form, with every file and field.
    min_upload_bytes: int = 0
    max_upload_bytes: int = 50 * MB
    # Each text field in a multipart form.
    max_field_bytes: int = 1 * MB
    max_header_bytes: int = 16 * KB
    max_url_bytes: int = 8 * KB

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if not isinstance(value, int) or value < 0:
                raise ValueError(f"{field.name} must be a whole number of 0 or more")
        for name in ("body_bytes", "file_bytes", "files", "upload_bytes"):
            if getattr(self, f"min_{name}") > getattr(self, f"max_{name}"):
                raise ValueError(f"min_{name} cannot be more than max_{name}")

    @classmethod
    def from_env(cls) -> "PayloadLimits":
        # For example PAYLOAD_MAX_FILE_BYTES=20971520.
        values = {field.name: first_env(f"PAYLOAD_{field.name.upper()}") for field in fields(cls)}
        return cls(**{name: int(value) for name, value in values.items() if value is not None})


class PayloadRejected(Exception):
    def __init__(self, status_code: int, key: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.key = key
        self.message = message

    @classmethod
    def too_large(cls, what: str, limit: int) -> "PayloadRejected":
        return cls(413, "PAYLOAD_TOO_LARGE", f"{what} cannot be more than {cls.size(limit)}")

    @classmethod
    def too_small(cls, what: str, limit: int) -> "PayloadRejected":
        return cls(400, "PAYLOAD_TOO_SMALL", f"{what} must be at least {cls.size(limit)}")

    @staticmethod
    def size(limit: int) -> str:
        for unit, name in ((MB, "MB"), (KB, "KB")):
            if limit >= unit and limit % unit == 0:
                return f"{limit // unit} {name}"
        return f"{limit} bytes"


class BodyCounter:
    def __init__(self, what: str, minimum: int, maximum: int) -> None:
        self.what = what
        self.minimum = minimum
        self.maximum = maximum
        self.total = 0

    def declared(self, size: int) -> None:
        if size > self.maximum:
            raise PayloadRejected.too_large(self.what, self.maximum)
        if size < self.minimum:
            raise PayloadRejected.too_small(self.what, self.minimum)

    def add(self, chunk: bytes) -> None:
        self.total += len(chunk)
        if self.total > self.maximum:
            raise PayloadRejected.too_large(self.what, self.maximum)

    def finish(self) -> None:
        if self.total < self.minimum:
            raise PayloadRejected.too_small(self.what, self.minimum)


class MultipartCounter(BodyCounter):
    def __init__(self, limits: PayloadLimits, boundary: bytes) -> None:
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
        super().add(chunk)
        if chunk and not self.malformed:
            try:
                self._parser.write(chunk)
            except FormParserError:
                # The application reports a broken form itself. The total is still limited here.
                self.malformed = True

    def finish(self) -> None:
        super().finish()
        if not self.malformed and self.files < self.limits.min_files:
            raise PayloadRejected(400, "TOO_FEW_FILES", f"Upload at least {self.limits.min_files} file(s)")

    def _part_begin(self) -> None:
        self._name = b""
        self._value = b""
        self._filename: bytes | None = None
        self._size = 0

    def _header_name(self, data: bytes, start: int, end: int) -> None:
        self._name += data[start:end]

    def _header_value(self, data: bytes, start: int, end: int) -> None:
        self._value += data[start:end]

    def _header_end(self) -> None:
        if self._name.lower() == b"content-disposition":
            self._filename = parse_options_header(self._value)[1].get(b"filename")
        self._name = b""
        self._value = b""

    def _headers_finished(self) -> None:
        # A file input left empty in a browser is sent with an empty name. It is not a file.
        if self._filename:
            self._count_file()

    def _count_file(self) -> None:
        self.files += 1
        if self.files > self.limits.max_files:
            raise PayloadRejected(
                413, "TOO_MANY_FILES", f"Upload no more than {self.limits.max_files} file(s)"
            )

    def _part_data(self, data: bytes, start: int, end: int) -> None:
        if self._filename == b"" and self._size == 0 and end > start:
            self._count_file()
        self._size += end - start
        if self._filename is None:
            if self._size > self.limits.max_field_bytes:
                raise PayloadRejected.too_large("Each form field", self.limits.max_field_bytes)
        elif self._size > self.limits.max_file_bytes:
            raise PayloadRejected.too_large("Each file", self.limits.max_file_bytes)

    def _part_end(self) -> None:
        if (self._filename or self._size) and self._filename is not None:
            if self._size < self.limits.min_file_bytes:
                raise PayloadRejected.too_small("Each file", self.limits.min_file_bytes)


class PayloadSizeMiddleware:
    BODY_METHODS: frozenset[str] = frozenset({"POST", "PUT", "PATCH"})

    def __init__(
        self,
        app: ASGIApp,
        limits: PayloadLimits | None = None,
        rules: dict[str, dict[str, int]] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        self.app = app
        self.limits = limits or PayloadLimits.from_env()
        # Per-API changes to the global limits, by path or by method and path:
        # {"POST /api/v1/documents*": {"max_file_bytes": 25 * MB, "min_files": 1}}.
        # When several match, they are applied in order and the last one wins.
        self.rules: list[tuple[str, str, dict[str, int]]] = []
        for target, changes in (rules or {}).items():
            replace(self.limits, **changes)
            method, _, path = target.rpartition(" ")
            self.rules.append((method.strip().upper(), path, changes))

    def limits_for(self, method: str, path: str) -> PayloadLimits:
        changes: dict[str, int] = {}
        for rule_method, pattern, rule in self.rules:
            if rule_method in ("", method) and fnmatch.fnmatchcase(path, pattern):
                changes |= rule
        return replace(self.limits, **changes) if changes else self.limits

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False
        rejected: PayloadRejected | None = None

        async def counted_receive() -> Message:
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
        method = scope["method"]
        limits = self.limits_for(method, scope["path"])
        url_bytes = len(scope.get("raw_path") or scope["path"].encode()) + len(scope["query_string"])
        if url_bytes > limits.max_url_bytes:
            raise PayloadRejected(414, "URL_TOO_LONG", "The URL is too long")
        if sum(len(name) + len(value) for name, value in scope["headers"]) > limits.max_header_bytes:
            raise PayloadRejected(431, "HEADERS_TOO_LARGE", "The request headers are too large")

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
    def _counter(content_type: str, limits: PayloadLimits) -> BodyCounter:
        kind, options = parse_options_header(content_type)
        if kind == b"multipart/form-data" and options.get(b"boundary"):
            return MultipartCounter(limits, options[b"boundary"])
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
