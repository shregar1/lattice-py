"""Provide reusable bytes operations.

Import BytesUtility from utilities.bytes.

Class:
    BytesUtility: Provide reusable bytes operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.bytes import BytesUtility
    >>> from inspect import signature
    >>> 'value' in signature(BytesUtility.from_text).parameters
    True
"""

import base64
from collections.abc import Iterator, Mapping
from typing import Any
from urllib.parse import urlencode

from pydantic_core import from_json, to_json, to_jsonable_python

from constants.encoding.encoding import Encoding
from utilities.abstraction import IUtility


class BytesUtility(IUtility):
    """Provide reusable bytes operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        from_text(value, encoding=...) (bytes): Construct the result from text.
        to_text(value, encoding=...) (str): Convert the input to text.
        from_json(value) (bytes): Construct the result from json.
        to_json(value) (Any): Convert the input to json.
        from_query(params) (bytes): Construct the result from query.
        from_base64(value) (bytes): Construct the result from base64.
        to_base64(value) (str): Convert the input to base64.
        split(value, size) (Iterator[bytes]): Split bytes utility.

    Example:
        >>> from utilities.bytes import BytesUtility
        >>> from inspect import signature
        >>> 'value' in signature(BytesUtility.from_text).parameters
        True
    """

    def from_text(self, value: str, encoding: str = Encoding.UTF_8) -> bytes:
        """Construct the result from text.

        Args:
            value (str): Value to process.
            encoding (str): Encoding.

        Returns:
            bytes: From text result for BytesUtility.

        Raises:
            None.
        """
        return value.encode(encoding)

    def to_text(self, value: bytes, encoding: str = Encoding.UTF_8) -> str:
        """Convert the input to text.

        Args:
            value (bytes): Value to process.
            encoding (str): Encoding.

        Returns:
            str: To text result for BytesUtility.

        Raises:
            None.
        """
        return value.decode(encoding)

    # Takes DTOs, dates, UUIDs and decimals too.
    def from_json(self, value: Any) -> bytes:
        """Construct the result from json.

        Args:
            value (Any): Value to process.

        Returns:
            bytes: From json result for BytesUtility.

        Raises:
            None.
        """
        return to_json(value)

    def to_json(self, value: bytes) -> Any:
        """Convert the input to json.

        Args:
            value (bytes): Value to process.

        Returns:
            Any: To json result for BytesUtility.

        Raises:
            None.
        """
        return from_json(value)

    # A list becomes a repeated parameter. A parameter set to None is left out.
    def from_query(self, params: Mapping[str, Any]) -> bytes:
        """Construct the result from query.

        Args:
            params (Mapping[str, Any]): Params.

        Returns:
            bytes: From query result for BytesUtility.

        Raises:
            None.
        """
        pairs = [
            (name, str(item).lower() if isinstance(item, bool) else item)
            for name, value in to_jsonable_python(dict(params)).items()
            for item in (value if isinstance(value, list) else [value])
            if item is not None
        ]
        return urlencode(pairs).encode(Encoding.ASCII)

    def from_base64(self, value: str) -> bytes:
        """Construct the result from base64.

        Args:
            value (str): Value to process.

        Returns:
            bytes: From base64 result for BytesUtility.

        Raises:
            None.
        """
        return base64.b64decode(value, validate=True)

    def to_base64(self, value: bytes) -> str:
        """Convert the input to base64.

        Args:
            value (bytes): Value to process.

        Returns:
            str: To base64 result for BytesUtility.

        Raises:
            None.
        """
        return base64.b64encode(value).decode(Encoding.ASCII)

    # Always gives at least one part, so an empty body is still sent.
    def split(self, value: bytes, size: int) -> Iterator[bytes]:
        """Split bytes utility.

        Args:
            value (bytes): Value to process.
            size (int): Number of units to process.

        Returns:
            Iterator[bytes]: Values yielded during split.

        Raises:
            ValueError: Size must be at least 1.
        """
        if size < 1:
            raise ValueError("size must be at least 1")
        for start in range(0, max(len(value), 1), size):
            yield value[start : start + size]

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "BytesUtility"
