"""Apply injection validation policy to the request lifecycle.

Import InjectionValidationMiddleware from middlewares.validation.injection. Install the middleware through the application middleware factory.

Class:
    InjectionValidationMiddleware: Apply injection validation policy to the request lifecycle.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.validation.injection import InjectionValidationMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(InjectionValidationMiddleware.validate_request).parameters
    True
"""

from typing import Any

from constants.regex import Regex
from middlewares.validation.abstraction import IValidationMiddleware

_PATTERNS = Regex.compile_patterns([Regex.XSS, Regex.SQL_INJECTION])


class InjectionValidationMiddleware(IValidationMiddleware):
    """Apply injection validation policy to the request lifecycle.

    Attributes:
        None.

    Methods:
        validate_request(request) (str | None): Validate request.

    Example:
        >>> from middlewares.validation.injection import InjectionValidationMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(InjectionValidationMiddleware.validate_request).parameters
        True
    """

    async def validate_request(self, request: Any) -> str | None:
        """Validate request.

        Args:
            request (Any): Incoming request and its scoped state.

        Returns:
            str | None: Validated request value.

        Raises:
            None.
        """
        for key, value in request.query_params.multi_items():
            if self._is_malicious(value):
                return f"Script or SQL injection detected in query parameter '{key}'"
        field = self._find(await self.json_body(request))
        return None if field is None else f"Script or SQL injection detected in field '{field}'"

    def _find(self, data: Any, path: str = "") -> str | None:
        """Find injection validation middleware.

        Args:
            data (Any): Input data for this operation.
            path (str): Location of the target resource.

        Returns:
            str | None: Find result for InjectionValidationMiddleware.

        Raises:
            None.
        """
        if isinstance(data, str):
            return path if self._is_malicious(data) else None
        if isinstance(data, dict):
            children = ((f"{path}.{key}" if path else key, value) for key, value in data.items())
        elif isinstance(data, list):
            children = ((f"{path}[{index}]", value) for index, value in enumerate(data))
        else:
            return None
        return next(
            (found for name, value in children if (found := self._find(value, name)) is not None), None
        )

    @staticmethod
    def _is_malicious(text: str) -> bool:
        """Return is malicious for InjectionValidationMiddleware.

        Args:
            text (str): Text.

        Returns:
            bool: Whether the is malicious check succeeds.

        Raises:
            None.
        """
        return any(pattern.search(text) for pattern in _PATTERNS)
