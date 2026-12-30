import time
from typing import Any
from uuid import uuid4

from constants.middleware import MiddlewareHeader
from constants.request_headers import correlation_headers, verified_headers
from dtos.middleware.request_context import PreRequestContext
from middlewares.abstraction import IMiddleware
from startup import logger
from utilities.hmac import DeviceHMAC
from utilities.request.client import client_ip, route_path
from utilities.request.context import clear_request_context, set_request_context
from utilities.request.response import error_response


class RequestContextMiddleware(IMiddleware):
    def __init__(self, app: Any, *, signer: DeviceHMAC):
        super().__init__(app)
        self.signer = signer

    async def dispatch(self, request: Any, call_next: Any) -> Any:
        started_at = time.perf_counter()
        urn = str(uuid4())
        fields, error = verified_headers(request.headers, self.signer)
        reference = fields["reference_id"]
        clear_request_context()
        pre = (
            None
            if error
            else PreRequestContext.from_verified(
                urn, reference, fields["device_fingerprint"], fields["idempotency_key"]
            )
        )
        values = {
            "request_id": urn,
            "pre_context": pre,
            "request_context": pre,
            **fields,
            "urn": urn,
            "transaction_id": urn,
            "transaction_urn": urn,
            "reference_urn": reference,
            "ip_address": client_ip(request),
            "user_agent": request.headers.get("user-agent"),
            "api_name": route_path(request.scope),
        }
        set_request_context(**values)
        try:
            for key, value in values.items():
                setattr(request.state, key, value)
            with logger.contextualize(
                urn=urn,
                reference_id=reference,
                reference_urn=reference,
                idempotency_key=pre.idempotency_key if pre else None,
                device_fingerprint=pre.device_fingerprint if pre else None,
            ):
                if error:
                    logger.warning("Rejected request: {}", error)
                    response = error_response(400, "BAD_REQUEST", error)
                else:
                    response = await call_next(request)
        finally:
            clear_request_context()
        response.headers.update(correlation_headers(urn, reference))
        duration = (time.perf_counter() - started_at) * 1000
        response.headers[MiddlewareHeader.RESPONSE_TIME] = f"{duration:.2f}"
        return response
