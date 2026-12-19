import re
import time
from typing import Any
from uuid import uuid4

from middlewares.abstraction import IMiddleware
from utilities.request.client import client_ip
from utilities.request.context import clear_request_context, set_request_context


class RequestContextMiddleware(IMiddleware):
    async def dispatch(self, request: Any, call_next: Any) -> Any:
        started_at = time.perf_counter()
        urn = str(uuid4())
        reference = request.headers.get("x-reference-urn") or request.headers.get("x-request-id") or ""
        # The reference is echoed back, so only plain identifiers are accepted.
        reference = reference if re.fullmatch(r"[A-Za-z0-9:._-]{1,128}", reference) else urn
        # Start empty so one request can never inherit another's identity.
        clear_request_context()
        values = {
            "urn": urn,
            "reference_urn": reference,
            "ip_address": client_ip(request),
            "user_agent": request.headers.get("user-agent"),
            "api_name": request.url.path,
        }
        set_request_context(**values)
        for key, value in values.items():
            setattr(request.state, key, value)
        try:
            response = await call_next(request)
        finally:
            clear_request_context()
        response.headers["x-transaction-urn"] = urn
        response.headers["x-reference-urn"] = reference
        response.headers["x-response-time"] = f"{(time.perf_counter() - started_at) * 1000:.2f}"
        return response

    @property
    def entity(self) -> str:
        return type(self).__name__
