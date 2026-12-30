"""Define the common interface for middlewares.validation.

Extend IValidationMiddleware when adding implementations to middlewares.validation.

Class:
    IValidationMiddleware: Define the shared validation middleware contract.

Method:
    None.

Var:
    None.

Example:
    >>> from middlewares.validation.abstraction import IValidationMiddleware
    >>> from inspect import signature
    >>> 'request' in signature(IValidationMiddleware.validate_request).parameters
    True
"""

import fnmatch
import json
from collections.abc import Sequence
from typing import Any

from starlette.responses import Response

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from middlewares.abstraction import IMiddleware
from utilities.request.client import route_path
from utilities.request.response import error_response


class IValidationMiddleware(IMiddleware):
    """Define the shared validation middleware contract.

    Attributes:
        exclude_paths (tuple): Exclude paths.
        exclude_methods (set): Exclude methods.

    Methods:
        validate_request(request) (str | None): Validate request.
        sanitize_response(body) (tuple[Any, list[str]]): Sanitize response.
        dispatch(request, call_next) (Any): Dispatch I validation middleware.
        json_body(request) (Any): Return json body for IValidationMiddleware.

    Example:
        >>> from middlewares.validation.abstraction import IValidationMiddleware
        >>> from inspect import signature
        >>> 'request' in signature(IValidationMiddleware.validate_request).parameters
        True
    """

    def __init__(
        self,
        app: Any,
        exclude_paths: Sequence[str] = (),
        exclude_methods: Sequence[str] = (),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize IValidationMiddleware.

        Args:
            app (Any): Application that owns the request lifecycle.
            exclude_paths (Sequence[str]): Exclude paths.
            exclude_methods (Sequence[str]): Exclude methods.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(app, *args, **kwargs)
        self.exclude_paths = tuple(exclude_paths)
        self.exclude_methods = {method.upper() for method in exclude_methods}

    async def validate_request(self, request: Any) -> str | None:
        """Validate request.

        Args:
            request (Any): Incoming request and its scoped state.

        Returns:
            str | None: Validated request value.

        Raises:
            None.
        """
        return None

    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        """Sanitize response.

        Args:
            body (Any): Payload supplied by the caller.

        Returns:
            tuple[Any, list[str]]: Sanitize response result for IValidationMiddleware.

        Raises:
            None.
        """
        return body, []

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        """Dispatch I validation middleware.

        Args:
            request (Any): Incoming request and its scoped state.
            call_next (Any): Next handler in the middleware chain.

        Returns:
            Any: Dispatch result for IValidationMiddleware.

        Raises:
            None.
        """
        if request.method in self.exclude_methods or any(
            fnmatch.fnmatchcase(route_path(request.scope), pattern) for pattern in self.exclude_paths
        ):
            return await call_next(request)
        error = await self.validate_request(request)
        if error:
            return error_response(HTTPStatus.UNPROCESSABLE_ENTITY, ExceptionKey.UNPROCESSABLE_ENTITY, error)
        response = await call_next(request)
        overrides = type(self).sanitize_response is not IValidationMiddleware.sanitize_response
        # Only JSON is read into memory; files and event streams pass straight through.
        if not overrides or not response.headers.get("content-type", "").startswith("application/json"):
            return response
        raw = b"".join([chunk async for chunk in response.body_iterator])
        try:
            sanitized, fields = self.sanitize_response(json.loads(raw))
        except ValueError:
            sanitized, fields = None, []
        if fields:
            self.logger.warning(f"{self.entity} removed response fields: {sorted(set(fields))}")
            raw = json.dumps(sanitized).encode()
        rebuilt = Response(raw, status_code=response.status_code)
        rebuilt.raw_headers = [
            (name, value)
            for name, value in response.raw_headers
            if name != b"content-length" and not (fields and name == b"etag")
        ] + [(b"content-length", str(len(raw)).encode())]
        return rebuilt

    @staticmethod
    async def json_body(request: Any) -> Any:
        """Return json body for IValidationMiddleware.

        Args:
            request (Any): Incoming request and its scoped state.

        Returns:
            Any: Json body result for IValidationMiddleware.

        Raises:
            None.
        """
        if not request.headers.get("content-type", "").lower().startswith("application/json"):
            return None
        try:
            return json.loads(await request.body())
        except ValueError:
            return None
