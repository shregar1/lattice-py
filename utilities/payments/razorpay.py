from typing import Any
from urllib.parse import urlencode

from utilities.env import first_env
from utilities.payments.abstraction import IPaymentGatewayUtility
from utilities.security.hmac import HMACUtility


class RazorpayGatewayUtility(IPaymentGatewayUtility):
    provider: str = "razorpay"

    RAZORPAY_API_BASE: str = "https://api.razorpay.com/v1"

    def __init__(
        self,
        key_id: str | None = None,
        key_secret: str | None = None,
        webhook_secret: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.key_id = key_id or first_env("RAZORPAY_KEY_ID")
        self.key_secret = key_secret or first_env("RAZORPAY_KEY_SECRET")
        self.webhook_secret = webhook_secret or first_env("RAZORPAY_WEBHOOK_SECRET")

    def is_configured(self) -> bool:
        return bool(self.key_id) and bool(self.key_secret)

    async def create_order(
        self,
        *,
        amount: int,
        currency: str,
        receipt: str,
        notes: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        key_id = self.key_id
        key_secret = self.key_secret
        result = await self._post_json(
            f"{self.RAZORPAY_API_BASE}/orders",
            auth=(key_id, key_secret),
            payload={
                "amount": amount,
                "currency": currency.upper(),
                "receipt": receipt,
                "notes": notes or {},
            },
        )
        body = result.get("body", {}) if isinstance(result.get("body"), dict) else {}
        if (
            not result["ok"]
            or not self._matches_order(body, amount, currency)
            or body.get("receipt") != receipt
        ):
            return self._failure(result)
        return {
            "ok": True,
            "status_code": result.get("status_code"),
            "provider": self.provider,
            "order_id": body["id"],
            "amount": body["amount"],
            "currency": body["currency"].upper(),
            "key_id": key_id,
            "raw": body,
        }

    async def recover_order(
        self, *, reference: str, amount: int, currency: str, **kwargs: Any
    ) -> dict[str, Any]:
        result = await self._get_json(
            f"{self.RAZORPAY_API_BASE}/orders?" + urlencode({"receipt": reference, "count": 2}),
            auth=(
                self.key_id,
                self.key_secret,
            ),
        )
        body = result.get("body", {})
        items = body.get("items") if isinstance(body, dict) else None
        if (
            not result["ok"]
            or not isinstance(items, list)
            or not all(isinstance(item, dict) for item in items)
        ):
            return self._failure(result)
        matches = [item for item in items if item.get("receipt") == reference]
        if len(matches) != 1 or not self._matches_order(matches[0], amount, currency):
            return self._failure(result)
        order = matches[0]
        return {
            "ok": True,
            "order_id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"].upper(),
            "key_id": self.key_id,
            "raw": order,
        }

    async def retrieve_payment(self, payment_id: str) -> dict[str, Any]:
        from urllib.parse import quote

        result = await self._get_json(
            f"{self.RAZORPAY_API_BASE}/payments/{quote(payment_id, safe='')}",
            auth=(
                self.key_id,
                self.key_secret,
            ),
        )
        if result["ok"] and (not payment_id or result["body"].get("id") != payment_id):
            return self._failure(result)
        return dict(result)

    def verify_payment_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        key_secret = self.key_secret
        if not key_secret or not order_id or not payment_id or not signature:
            return False
        return HMACUtility().verify(key_secret, f"{order_id}|{payment_id}", signature)

    def verify_webhook_signature(self, raw_body: bytes, signature: str) -> bool:
        webhook_secret = self.webhook_secret
        if not webhook_secret or not signature:
            return False
        import hashlib
        import hmac

        try:
            expected = hmac.new(
                webhook_secret.encode("utf-8") if isinstance(webhook_secret, str) else webhook_secret,
                raw_body if isinstance(raw_body, bytes) else raw_body.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            return hmac.compare_digest(expected, signature)
        except (TypeError, ValueError, AttributeError):
            return False

    @property
    def entity(self) -> str:
        return type(self).__name__
