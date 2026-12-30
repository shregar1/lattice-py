"""Apply PII redaction policy to the request lifecycle.

Import PIIRedactionMiddleware from middlewares.validation.pii. Install the middleware through the application middleware factory.

Class:
    PIIRedactionMiddleware: Apply PII redaction policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.validation.pii import PIIRedactionMiddleware
    >>> from inspect import signature
    >>> 'body' in signature(PIIRedactionMiddleware.sanitize_response).parameters
    True
"""

import re
from typing import Any

from constants.middleware import PIIRedaction
from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware


class PIIRedactionMiddleware(IValidationMiddleware):
    """Apply PII redaction policy to the request lifecycle.

    Attributes:
        None.

    Methods:
        sanitize_response(body) (tuple[Any, list[str]]): Sanitize response.

    Example:
        >>> from middlewares.validation.pii import PIIRedactionMiddleware
        >>> from inspect import signature
        >>> 'body' in signature(PIIRedactionMiddleware.sanitize_response).parameters
        True
    """

    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        """Sanitize response.

        Args:
            body (Any): Payload supplied by the caller.

        Returns:
            tuple[Any, list[str]]: Sanitize response result for PIIRedactionMiddleware.

        Raises:
            None.
        """
        fields: list[str] = []
        return self._redact(body, fields), fields

    def _redact(self, data: Any, fields: list[str], path: str = "") -> Any:
        """Redact PII redaction middleware.

        Args:
            data (Any): Input data for this operation.
            fields (list[str]): Fields.
            path (str): Location of the target resource.

        Returns:
            Any: Redact result for PIIRedactionMiddleware.

        Raises:
            None.
        """
        if isinstance(data, dict):
            return {
                key: self._redact(value, fields, f"{path}.{key}" if path else key)
                for key, value in data.items()
            }
        if isinstance(data, list):
            return [self._redact(item, fields, path) for item in data]
        if isinstance(data, str) and self._is_pii(data):
            fields.append(path)
            return PIIRedaction.REPLACEMENT
        return data

    @staticmethod
    def _is_pii(value: str) -> bool:
        """Return is pii for PIIRedactionMiddleware.

        Args:
            value (str): Value to process.

        Returns:
            bool: Whether the is pii check succeeds.

        Raises:
            None.
        """
        return bool(
            re.match(Regex.SSN, value) or re.match(Regex.CARD, value.replace("-", "").replace(" ", ""))
        )
