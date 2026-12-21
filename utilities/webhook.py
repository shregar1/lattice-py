import json
import time
from typing import Any

import httpx

from utilities.abstraction import IUtility
from utilities.security.hmac import HMACUtility


class WebhookUtility(IUtility):
    SIGNATURE_HEADER: str = "x-webhook-signature"
    TIMESTAMP_HEADER: str = "x-webhook-timestamp"

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.timeout_seconds = timeout_seconds
        self.transport = transport

    async def post(
        self,
        url: str,
        payload: dict[str, Any],
        *,
        headers: dict[str, str] | None = None,
        secret: str | None = None,
    ) -> dict[str, Any]:
        body = json.dumps(payload, separators=(",", ":"), default=str)
        request_headers = {"content-type": "application/json", **(headers or {})}
        if secret:
            timestamp = str(int(time.time()))
            request_headers[self.TIMESTAMP_HEADER] = timestamp
            request_headers[self.SIGNATURE_HEADER] = HMACUtility().generate(secret, f"{timestamp}.{body}")
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, transport=self.transport) as client:
                response = await client.post(url, content=body, headers=request_headers)
        except httpx.HTTPError as exc:
            # URLs can carry tokens (Slack, Telegram), so only the error type is logged.
            self.logger.error("Webhook request failed: {}", type(exc).__name__)
            return {"ok": False, "status_code": 0, "body": None, "error": type(exc).__name__}
        try:
            data: Any = response.json()
        except ValueError:
            data = response.text
        return {"ok": response.is_success, "status_code": response.status_code, "body": data}

    def verify(
        self, secret: str, body: str, timestamp: str, signature: str, tolerance_seconds: int = 300
    ) -> bool:
        if not timestamp.isdigit() or abs(time.time() - int(timestamp)) > tolerance_seconds:
            return False
        return HMACUtility().verify(secret, f"{timestamp}.{body}", signature)

    @property
    def entity(self) -> str:
        return type(self).__name__
