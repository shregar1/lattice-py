import fnmatch
import json
from collections.abc import Sequence
from typing import Any

from starlette.responses import Response

from constants.exception import ExceptionKey
from constants.http import HTTPStatus
from middlewares.abstraction import IMiddleware
from utilities.request.response import error_response


class IValidationMiddleware(IMiddleware):
    def __init__(
        self,
        app: Any,
        exclude_paths: Sequence[str] = (),
        exclude_methods: Sequence[str] = (),
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(app, *args, **kwargs)
        self.exclude_paths = tuple(exclude_paths)
        self.exclude_methods = {method.upper() for method in exclude_methods}

    async def validate_request(self, request: Any) -> str | None:
        return None

    def sanitize_response(self, body: Any) -> tuple[Any, list[str]]:
        return body, []

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        if request.method in self.exclude_methods or any(
            fnmatch.fnmatch(request.url.path, pattern) for pattern in self.exclude_paths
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
            self.logger.warning("{} removed response fields: {}", self.entity, sorted(set(fields)))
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
        if not request.headers.get("content-type", "").lower().startswith("application/json"):
            return None
        try:
            return json.loads(await request.body())
        except ValueError:
            return None

    @property
    def entity(self) -> str:
        return type(self).__name__
