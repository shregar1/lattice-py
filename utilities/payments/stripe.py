"""Provide reusable stripe gateway operations.

Import StripeGatewayUtility from utilities.payments.stripe.

Class:
    StripeGatewayUtility: Provide reusable stripe gateway operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.payments.stripe import StripeGatewayUtility
    >>> hasattr(StripeGatewayUtility, "STRIPE_API_BASE")
    True
"""

from typing import Any
from urllib.parse import quote, urlsplit

from utilities.env import first_env
from utilities.payments.abstraction import IPaymentGatewayUtility


class StripeGatewayUtility(IPaymentGatewayUtility):
    """Provide reusable stripe gateway operations.

    Attributes:
        provider (str): Provider.
        STRIPE_API_BASE (str): Named value for stripe api base.
        secret_key (bool): Secret key.
        webhook_secret (bool): Webhook secret.
        entity (str): Name used to identify the component within its layer.

    Methods:
        is_configured() (bool): Check whether is configured.
        create_checkout_session(*, amount, currency, purpose, payment_urn, success_url, cancel_url, customer_email=None, idempotency_key=None) (dict[str, Any]): Create checkout session.
        retrieve_checkout_session(session_id, *, amount=None, currency=None, payment_urn=None) (dict[str, Any]): Return retrieve checkout session for StripeGatewayUtility.
        verify_webhook_signature(raw_body, signature_header) (bool): Verify webhook signature.

    Example:
        >>> from utilities.payments.stripe import StripeGatewayUtility
        >>> hasattr(StripeGatewayUtility, "STRIPE_API_BASE")
        True
    """

    provider: str = "stripe"

    STRIPE_API_BASE: str = "https://api.stripe.com"

    def __init__(
        self,
        secret_key: str | None = None,
        webhook_secret: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize StripeGatewayUtility.

        Args:
            secret_key (str | None): Secret key.
            webhook_secret (str | None): Webhook secret.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.secret_key = secret_key or first_env("STRIPE_SECRET_KEY")
        self.webhook_secret = webhook_secret or first_env("STRIPE_WEBHOOK_SECRET")

    def is_configured(self) -> bool:
        """Check whether is configured.

        Args:
            None.

        Returns:
            bool: Whether the configured condition holds.

        Raises:
            None.
        """
        return bool(self.secret_key)

    @staticmethod
    def _matches_payment(body: dict[str, Any], payment_urn: str) -> bool:
        """Return matches payment for StripeGatewayUtility.

        Args:
            body (dict[str, Any]): Payload supplied by the caller.
            payment_urn (str): Identifier for the payment.

        Returns:
            bool: Whether the matches payment check succeeds.

        Raises:
            None.
        """
        metadata = body.get("metadata")
        return (
            bool(payment_urn.strip())
            and isinstance(metadata, dict)
            and metadata.get("payment_urn") == payment_urn
        )

    async def create_checkout_session(
        self,
        *,
        amount: int,
        currency: str,
        purpose: str,
        payment_urn: str,
        success_url: str,
        cancel_url: str,
        customer_email: str | None = None,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        """Create checkout session.

        Args:
            amount (int): Amount.
            currency (str): Currency.
            purpose (str): Purpose.
            payment_urn (str): Identifier for the payment.
            success_url (str): Success url.
            cancel_url (str): Cancel url.
            customer_email (str | None): Customer email.
            idempotency_key (str | None): Key used to recognize a retried operation.

        Returns:
            dict[str, Any]: Checkout session returned to the caller.

        Raises:
            None.
        """
        secret = self.secret_key
        form: dict[str, Any] = {
            "mode": "payment",
            "line_items[0][price_data][currency]": currency.lower(),
            "line_items[0][price_data][unit_amount]": amount,
            "line_items[0][price_data][product_data][name]": purpose,
            "line_items[0][quantity]": 1,
            "success_url": success_url,
            "cancel_url": cancel_url,
            "metadata[payment_urn]": payment_urn,
        }
        if customer_email:
            form["customer_email"] = customer_email
        result = await self._post_json(
            f"{self.STRIPE_API_BASE}/v1/checkout/sessions",
            auth=(secret, ""),
            headers={"Idempotency-Key": idempotency_key} if idempotency_key else None,
            form=form,
        )
        body = result.get("body", {}) if isinstance(result.get("body"), dict) else {}
        session_url = body.get("url")
        try:
            url = urlsplit(session_url) if isinstance(session_url, str) else None
            valid_link = url is not None and url.scheme == "https" and bool(url.hostname)
        except ValueError:
            valid_link = False
        if (
            not result["ok"]
            or not self._matches_order(body, amount, currency, amount_field="amount_total")
            or not self._matches_payment(body, payment_urn)
            or not valid_link
        ):
            return self._failure(result)
        return {
            "ok": True,
            "status_code": result.get("status_code"),
            "provider": self.provider,
            "order_id": body["id"],
            "session_id": body["id"],
            "session_url": session_url,
            "amount": body["amount_total"],
            "currency": body["currency"].upper(),
            "raw": body,
        }

    async def retrieve_checkout_session(
        self,
        session_id: str,
        *,
        amount: int | None = None,
        currency: str | None = None,
        payment_urn: str | None = None,
    ) -> dict[str, Any]:
        """Return retrieve checkout session for StripeGatewayUtility.

        Args:
            session_id (str): Identifier for the session.
            amount (int | None): Amount.
            currency (str | None): Currency.
            payment_urn (str | None): Identifier for the payment.

        Returns:
            dict[str, Any]: Retrieve checkout session result for StripeGatewayUtility.

        Raises:
            None.
        """
        secret = self.secret_key
        result = await self._get_json(
            f"{self.STRIPE_API_BASE}/v1/checkout/sessions/{quote(session_id, safe='')}",
            auth=(secret, ""),
        )
        body = result.get("body", {}) if isinstance(result.get("body"), dict) else {}
        if (
            not result["ok"]
            or body.get("id") != session_id
            or not self._matches_order(body, amount, currency, amount_field="amount_total")
            or (payment_urn is not None and not self._matches_payment(body, payment_urn))
        ):
            return self._failure(result)
        return {
            "ok": body.get("payment_status") == "paid",
            "status_code": result.get("status_code"),
            "provider": self.provider,
            "session_id": body["id"],
            "payment_status": body.get("payment_status"),
            "payment_intent": body.get("payment_intent"),
            "amount_total": body.get("amount_total"),
            "currency": body.get("currency"),
            "raw": body,
        }

    def verify_webhook_signature(self, raw_body: bytes, signature_header: str) -> bool:
        """Verify webhook signature.

        Args:
            raw_body (bytes): Raw body.
            signature_header (str): Signature header.

        Returns:
            bool: Whether the verify webhook signature check succeeds.

        Raises:
            None.
        """
        secret = self.webhook_secret
        if not secret or not signature_header:
            return False
        import stripe
        import time

        try:
            timestamps = [
                int(part.split("=", 1)[1])
                for part in signature_header.split(",")
                if part.strip().startswith("t=")
            ]
            if len(timestamps) != 1 or abs(time.time() - timestamps[0]) > 300:
                return False
            payload = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
            return bool(
                stripe.WebhookSignature.verify_header(payload, signature_header, secret, tolerance=300)
            )
        except (ValueError, TypeError, stripe.SignatureVerificationError):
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
