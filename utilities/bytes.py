import base64
from collections.abc import Iterator, Mapping
from typing import Any
from urllib.parse import urlencode

from pydantic_core import from_json, to_json, to_jsonable_python

from constants.encoding.encoding import Encoding
from utilities.abstraction import IUtility


class BytesUtility(IUtility):
    def from_text(self, value: str, encoding: str = Encoding.UTF_8) -> bytes:
        return value.encode(encoding)

    def to_text(self, value: bytes, encoding: str = Encoding.UTF_8) -> str:
        return value.decode(encoding)

    # Takes DTOs, dates, UUIDs and decimals too.
    def from_json(self, value: Any) -> bytes:
        return to_json(value)

    def to_json(self, value: bytes) -> Any:
        return from_json(value)

    # A list becomes a repeated parameter. A parameter set to None is left out.
    def from_query(self, params: Mapping[str, Any]) -> bytes:
        pairs = [
            (name, str(item).lower() if isinstance(item, bool) else item)
            for name, value in to_jsonable_python(dict(params)).items()
            for item in (value if isinstance(value, list) else [value])
            if item is not None
        ]
        return urlencode(pairs).encode(Encoding.ASCII)

    def from_base64(self, value: str) -> bytes:
        return base64.b64decode(value, validate=True)

    def to_base64(self, value: bytes) -> str:
        return base64.b64encode(value).decode(Encoding.ASCII)

    # Always gives at least one part, so an empty body is still sent.
    def split(self, value: bytes, size: int) -> Iterator[bytes]:
        if size < 1:
            raise ValueError("size must be at least 1")
        for start in range(0, max(len(value), 1), size):
            yield value[start : start + size]

    @property
    def entity(self) -> str:
        return "BytesUtility"
