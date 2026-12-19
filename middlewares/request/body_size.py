from typing import Any

from middlewares.abstraction import IMiddleware
from utilities.response import error_response


class BodySizeLimitMiddleware(IMiddleware):
    def __init__(self, app: Any, max_bytes: int = 10 * 1024 * 1024, *args: Any, **kwargs: Any) -> None:
        super().__init__(app, *args, **kwargs)
        self.max_bytes = max_bytes

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        declared = request.headers.get("content-length", "")
        if declared.isdigit():
            if int(declared) > self.max_bytes:
                return self._reject()
        elif "transfer-encoding" in request.headers:
            # No declared length, so count the body as it arrives.
            chunks, size = [], 0
            async for chunk in request.stream():
                size += len(chunk)
                if size > self.max_bytes:
                    return self._reject()
                chunks.append(chunk)
            request._body = b"".join(chunks)
        return await call_next(request)

    def _reject(self) -> Any:
        return error_response(
            413, "PAYLOAD_TOO_LARGE", f"The request body is limited to {self.max_bytes} bytes"
        )

    @property
    def entity(self) -> str:
        return type(self).__name__
