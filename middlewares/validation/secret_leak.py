"""Apply secret leak policy to the request lifecycle.

Import SecretLeakMiddleware from middlewares.validation.secret_leak. Install the middleware through the application middleware factory.

Class:
    SecretLeakMiddleware: Apply secret leak policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.validation.secret_leak import SecretLeakMiddleware
    >>> from inspect import signature
    >>> 'body' in signature(SecretLeakMiddleware.sanitize_response).parameters
    True
"""

import re
from collections.abc import Sequence
from typing import Any

from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware


class SecretLeakMiddleware(IValidationMiddleware):
    """Apply secret leak policy to the request lifecycle.

    Attributes:
        names (Any): Names.
        values (Any): Values.

    Methods:
        sanitize_response(body) (tuple[Any, list[str]]): Sanitize response.

    Example:
        >>> from middlewares.validation.secret_leak import SecretLeakMiddleware
        >>> from inspect import signature
        >>> 'body' in signature(SecretLeakMiddleware.sanitize_response).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        extra_names: Sequence[str | re.Pattern[str]] = (),
        extra_values: Sequence[str | re.Pattern[str]] = (),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize SecretLeakMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            extra_names (Sequence[str | re.Pattern[str]]): Extra names.
            extra_values (Sequence[str | re.Pattern[str]]): Extra values.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.names = Regex.compile_patterns([*Regex.SECRET_NAMES, *extra_names])
        self.values = Regex.compile_patterns([*Regex.SECRET_VALUES, *extra_values])

    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        """Sanitize response.

        Args:
            body (Any): Payload supplied by the caller.

        Returns:
            tuple[Any, list[str]]: Sanitize response result for SecretLeakMiddleware.

        Raises:
            None.
        """
        fields: list[str] = []
        return self._strip(body, fields), fields

    def _strip(self, data: Any, fields: list[str], path: str = "") -> Any:
        """Strip secret leak middleware.

        Args:
            data (Any): Input data for this operation.
            fields (list[str]): Fields.
            path (str): Location of the target resource.

        Returns:
            Any: Strip result for SecretLeakMiddleware.

        Raises:
            None.
        """
        if isinstance(data, list):
            return [self._strip(item, fields, path) for item in data]
        if not isinstance(data, dict):
            return data
        cleaned = {}
        for key, value in data.items():
            field = f"{path}.{key}" if path else key
            if self._is_secret(key, value):
                fields.append(field)
            else:
                cleaned[key] = self._strip(value, fields, field)
        return cleaned

    def _is_secret(self, key: str, value: Any) -> bool:
        """Return is secret for SecretLeakMiddleware.

        Args:
            key (str): Lookup key for the requested entry.
            value (Any): Value to process.

        Returns:
            bool: Whether the is secret check succeeds.

        Raises:
            None.
        """
        if not isinstance(value, str) or not value:
            return False
        return any(name.search(key) for name in self.names) or any(
            pattern.search(value) for pattern in self.values
        )
