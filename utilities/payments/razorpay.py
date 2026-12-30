"""Provide reusable razorpay gateway operations.

Import RazorpayGatewayUtility from utilities.payments.razorpay.

Class:
    RazorpayGatewayUtility: Provide reusable razorpay gateway operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.payments.razorpay import RazorpayGatewayUtility
    >>> hasattr(RazorpayGatewayUtility, "RAZORPAY_API_BASE")
    True
"""

from typing import Any
from urllib.parse import urlencode

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.env import first_env
from utilities.payments.abstraction import IPaymentGatewayUtility


class RazorpayGatewayUtility(IPaymentGatewayUtility):
    """Provide reusable razorpay gateway operations.

    Attributes:
        provider (str): Provider.
        RAZORPAY_API_BASE (str): Named value for razorpay api base.
        key_id (bool): Identifier for the key.
        key_secret (bool): Key secret.
        webhook_secret (bool): Webhook secret.
        entity (str): Name used to identify the component within its layer.

    Methods:
        is_configured() (bool): Check whether is configured.
        create_order(*, amount, currency, receipt, notes=None) (dict[str, Any]): Create order.
        recover_order(*, reference, amount, currency, **kwargs) (dict[str, Any]): Recover order.
        retrieve_payment(payment_id) (dict[str, Any]): Return retrieve payment for RazorpayGatewayUtility.
        verify_payment_signature(order_id, payment_id, signature) (bool): Verify payment signature.
        verify_webhook_signature(raw_body, signature) (bool): Verify webhook signature.

    Example:
        >>> from utilities.payments.razorpay import RazorpayGatewayUtility
        >>> hasattr(RazorpayGatewayUtility, "RAZORPAY_API_BASE")
        True
    """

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
        """Initialize RazorpayGatewayUtility.

        Args:
            key_id (str | None): Identifier for the key.
            key_secret (str | None): Key secret.
            webhook_secret (str | None): Webhook secret.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.key_id = key_id or first_env("RAZORPAY_KEY_ID")
        self.key_secret = key_secret or first_env("RAZORPAY_KEY_SECRET")
        self.webhook_secret = webhook_secret or first_env("RAZORPAY_WEBHOOK_SECRET")

    def is_configured(self) -> bool:
        """Check whether is configured.

        Args:
            None.

        Returns:
            bool: Whether the configured condition holds.

        Raises:
            None.
        """
        return bool(self.key_id) and bool(self.key_secret)

    async def create_order(
        self,
        *,
        amount: int,
        currency: str,
        receipt: str,
        notes: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create order.

        Args:
            amount (int): Amount.
            currency (str): Currency.
            receipt (str): Receipt.
            notes (dict[str, Any] | None): Notes.

        Returns:
            dict[str, Any]: Order returned to the caller.

        Raises:
            None.
        """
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
        """Recover order.

        Args:
            reference (str): Reference.
            amount (int): Amount.
            currency (str): Currency.
            kwargs (Any): Additional keyword arguments.

        Returns:
            dict[str, Any]: Recover order result for RazorpayGatewayUtility.

        Raises:
            None.
        """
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
        """Return retrieve payment for RazorpayGatewayUtility.

        Args:
            payment_id (str): Identifier for the payment.

        Returns:
            dict[str, Any]: Retrieve payment result for RazorpayGatewayUtility.

        Raises:
            None.
        """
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
        """Verify payment signature.

        Args:
            order_id (str): Identifier for the order.
            payment_id (str): Identifier for the payment.
            signature (str): Signature.

        Returns:
            bool: Whether the verify payment signature check succeeds.

        Raises:
            None.
        """
        key_secret = self.key_secret
        if not key_secret or not order_id or not payment_id or not signature:
            return False
        return (
            UtilityDependency(Utility.HMAC)
            .resolve()
            .verify(key_secret, f"{order_id}|{payment_id}", signature)
        )

    def verify_webhook_signature(self, raw_body: bytes, signature: str) -> bool:
        """Verify webhook signature.

        Args:
            raw_body (bytes): Raw body.
            signature (str): Signature.

        Returns:
            bool: Whether the verify webhook signature check succeeds.

        Raises:
            None.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
