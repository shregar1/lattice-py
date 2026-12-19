from abc import abstractmethod
from typing import Any

import httpx

from utilities.abstraction import IUtility


class IPaymentGatewayUtility(IUtility):
    provider: str = ""

    @abstractmethod
    def is_configured(self) -> bool:
        pass

    async def _http_request(self, method, url, *, timeout_seconds, **kwargs):
        if not self.is_configured():
            raise RuntimeError("Payment gateway is not configured")
        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            return await client.request(method, url, **kwargs)

    async def _post_json(
        self,
        url: str,
        *,
        auth: Any | None = None,
        headers: dict[str, str] | None = None,
        payload: dict[str, Any] | None = None,
        form: dict[str, Any] | None = None,
        timeout_seconds: float = 15.0,
    ) -> dict[str, Any]:
        try:
            response = await self._http_request(
                "POST",
                url,
                timeout_seconds=timeout_seconds,
                auth=auth,
                headers=headers,
                **({"data": form} if form is not None else {"json": payload or {}}),
            )
            try:
                body = response.json()
            except Exception:
                body = {"raw": response.text}
            return {
                "ok": 200 <= response.status_code < 300,
                "status_code": response.status_code,
                "body": body,
            }
        except Exception as exc:
            self.logger.error("Gateway request failed", provider=self.provider, error_type=type(exc).__name__)
            return {"ok": False, "status_code": 0, "body": {"error": str(exc)}}

    async def _get_json(
        self,
        url: str,
        *,
        auth: Any | None = None,
        headers: dict[str, str] | None = None,
        timeout_seconds: float = 15.0,
    ) -> dict[str, Any]:
        try:
            response = await self._http_request(
                "GET",
                url,
                timeout_seconds=timeout_seconds,
                auth=auth,
                headers=headers,
            )
            try:
                body = response.json()
            except Exception:
                body = {"raw": response.text}
            return {
                "ok": 200 <= response.status_code < 300,
                "status_code": response.status_code,
                "body": body,
            }
        except Exception as exc:
            self.logger.error("Gateway request failed", provider=self.provider, error_type=type(exc).__name__)
            return {"ok": False, "status_code": 0, "body": {"error": str(exc)}}

    @property
    def entity(self) -> str:
        return type(self).__name__
