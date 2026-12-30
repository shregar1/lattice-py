from abc import abstractmethod
from typing import Any, TypedDict

import httpx

from utilities.abstraction import IUtility


class GatewayResult(TypedDict):
    ok: bool
    status_code: int
    body: dict[str, Any]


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

    async def _request_json(
        self,
        method: str,
        url: str,
        *,
        timeout_seconds: float = 15.0,
        **kwargs: Any,
    ) -> GatewayResult:
        try:
            response = await self._http_request(method, url, timeout_seconds=timeout_seconds, **kwargs)
        except (httpx.HTTPError, RuntimeError) as exc:
            self.logger.error(f"{self.provider} gateway request failed: {type(exc).__name__}")
            return {"ok": False, "status_code": 0, "body": {"error": "gateway_unavailable"}}
        try:
            body = response.json()
        except ValueError:
            body = None
        if not isinstance(body, dict):
            return {"ok": False, "status_code": response.status_code, "body": {"error": "invalid_response"}}
        return {
            "ok": response.is_success and body.get("error") is None,
            "status_code": response.status_code,
            "body": body,
        }

    async def _post_json(
        self,
        url: str,
        *,
        payload: dict[str, Any] | None = None,
        form: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> GatewayResult:
        content = {"data": form} if form is not None else {"json": payload or {}}
        return await self._request_json("POST", url, **content, **kwargs)

    async def _get_json(self, url: str, **kwargs: Any) -> GatewayResult:
        return await self._request_json("GET", url, **kwargs)

    @staticmethod
    def _matches_order(
        order: dict[str, Any],
        amount: int | None,
        currency: str | None,
        *,
        amount_field: str = "amount",
    ) -> bool:
        order_id = order.get("id")
        total = order.get(amount_field)
        unit = order.get("currency")
        return (
            isinstance(order_id, str)
            and bool(order_id.strip())
            and type(total) is int
            and total >= 0
            and (amount is None or total == amount)
            and isinstance(unit, str)
            and bool(unit.strip())
            and (currency is None or unit.upper() == currency.upper())
        )

    def _failure(self, result: GatewayResult) -> dict[str, Any]:
        if not result["ok"]:
            return {**result, "provider": self.provider}
        return {
            "ok": False,
            "status_code": result.get("status_code"),
            "provider": self.provider,
            "body": {"error": "invalid_order"},
        }

    @property
    def entity(self) -> str:
        return type(self).__name__
