"""Define webhook pydantic utilities types.

Import WebhookField, StripeWebhookField from utilities.pydantic.webhook.

Class:
    WebhookField: Define webhook field behavior for IField.
    StripeWebhookField: Define stripe webhook field behavior for WebhookField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.webhook import WebhookField
    >>> hasattr(WebhookField, "RULES")
    True
"""

import hashlib
import hmac
import json
import time
from collections.abc import Mapping
from typing import Any, ClassVar

from pydantic_core import PydanticCustomError

from constants.http.header import HTTPHeader
from utilities.pydantic.abstraction import IField


# A webhook that somebody signed. It takes the request as it came, {"body": bytes, "headers": {...}},
# and gives the payload in the type of the annotation once the signature matches:
#   event: OrderPaidDTO = WebhookField(secret=lambda: configuration.webhook_secret)
# The secret is text, or a function that reads it when a webhook arrives.
class WebhookField(IField):
    """Define webhook field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        CHECKED (Any): Named value for checked.

    Methods:
        create(options) (Any): Create webhook field.
        validate(value, check_type) (Any): Validate webhook field.
        check_signature(body, headers) (None): Check signature.
        read_signature(headers) (tuple[str | None, tuple[str, ...]]): Read signature.

    Example:
        >>> from utilities.pydantic.webhook import WebhookField
        >>> hasattr(WebhookField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Signed webhook, as it was received",
        "signature_header": HTTPHeader.X_WEBHOOK_SIGNATURE,
        # What comes before the signature in the header, such as "sha256=".
        "prefix": "",
        "algorithm": "sha256",
        # Only used when the sender signs the time as well.
        "tolerance_seconds": 300,
    }
    CHECKED = IField.CHECKED | {
        "secret",
        "signature_header",
        "timestamp_header",
        "prefix",
        "algorithm",
        "tolerance_seconds",
    }

    @classmethod
    def create(cls, options: dict[str, Any]) -> Any:
        """Create webhook field.

        Args:
            options (dict[str, Any]): Options controlling the operation.

        Returns:
            Any: Create result for WebhookField.

        Raises:
            ValueError: A webhook field needs a secret.
        """
        if not options.get("secret"):
            raise ValueError("A webhook field needs a secret")
        return super().create(options)

    # The signature covers the bytes that were sent, so it is checked before anything reads them.
    def validate(self, value: Any, check_type: Any) -> Any:
        """Validate webhook field.

        Args:
            value (Any): Value to process.
            check_type (Any): Check type.

        Returns:
            Any: Validate result for WebhookField.

        Raises:
            PydanticCustomError: Invalid_json.
        """
        body, headers = self._request(value)
        self.check_signature(body, headers)
        try:
            payload = json.loads(body)
        except (ValueError, RecursionError):
            raise PydanticCustomError("invalid_json", "Webhook body is not JSON") from None
        return super().validate(payload, check_type)

    def check_signature(self, body: bytes, headers: dict[str, str]) -> None:
        """Check signature.

        Args:
            body (bytes): Payload supplied by the caller.
            headers (dict[str, str]): Header values for the exchange.

        Returns:
            None.

        Raises:
            None.
        """
        timestamp, signatures = self.read_signature(headers)
        signed = body
        if timestamp is not None:
            self._check_time(timestamp)
            signed = timestamp.encode() + b"." + body
        expected = hmac.new(self._secret(), signed, getattr(hashlib, self.rules["algorithm"]))
        wanted = expected.hexdigest().encode()
        # Every one is compared, so the time taken does not tell which was close.
        matches = [hmac.compare_digest(wanted, item.encode()) for item in signatures]
        if not any(matches):
            raise self._refused()

    # The signed time, if there is one, and the signatures. A sender with its own format changes this.
    def read_signature(self, headers: dict[str, str]) -> tuple[str | None, tuple[str, ...]]:
        """Read signature.

        Args:
            headers (dict[str, str]): Header values for the exchange.

        Returns:
            tuple[str | None, tuple[str, ...]]: Read signature result for WebhookField.

        Raises:
            None.
        """
        signature = headers.get(self.rules["signature_header"].lower(), "")
        prefix = self.rules["prefix"]
        if not signature.startswith(prefix):
            raise self._refused()
        name = self.rules.get("timestamp_header")
        timestamp = None if name is None else headers.get(name.lower(), "")
        return timestamp, (signature[len(prefix) :],)

    def _check_time(self, timestamp: str) -> None:
        """Check time.

        Args:
            timestamp (str): Time at which the event was recorded.

        Returns:
            None.

        Raises:
            PydanticCustomError: Webhook_expired.
        """
        if not (timestamp.isascii() and timestamp.isdigit() and len(timestamp) <= 12):
            raise self._refused()
        if abs(time.time() - int(timestamp)) > self.rules["tolerance_seconds"]:
            raise PydanticCustomError("webhook_expired", "Webhook is too old")

    # Without a secret nothing can be trusted: that is a fault of the server, not of the sender.
    def _secret(self) -> bytes:
        """Return secret for WebhookField.

        Args:
            None.

        Returns:
            bytes: Secret result for WebhookField.

        Raises:
            RuntimeError: The webhook secret is not configured.
        """
        secret = self.rules["secret"]
        secret = secret() if callable(secret) else secret
        if not secret:
            raise RuntimeError("The webhook secret is not configured")
        return secret if isinstance(secret, bytes) else str(secret).encode()

    @staticmethod
    def _request(value: Any) -> tuple[bytes, dict[str, str]]:
        """Request webhook field.

        Args:
            value (Any): Value to process.

        Returns:
            tuple[bytes, dict[str, str]]: Request result for WebhookField.

        Raises:
            PydanticCustomError: Invalid_webhook.
        """
        body = value.get("body") if isinstance(value, Mapping) else None
        headers = value.get("headers") if isinstance(value, Mapping) else None
        if not isinstance(body, bytes) or not isinstance(headers, Mapping):
            raise PydanticCustomError("invalid_webhook", "Give the webhook as its raw body and its headers")
        return body, {str(name).lower(): str(item) for name, item in headers.items()}

    # One answer for every reason, so a sender cannot learn what was wrong.
    @staticmethod
    def _refused() -> PydanticCustomError:
        """Return refused for WebhookField.

        Args:
            None.

        Returns:
            PydanticCustomError: Refused result for WebhookField.

        Raises:
            None.
        """
        return PydanticCustomError("invalid_signature", "Webhook signature is not valid")


# Stripe sends the time and the signatures in one header: "t=1700000000,v1=...,v1=...".
class StripeWebhookField(WebhookField):
    """Define stripe webhook field behavior for WebhookField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        read_signature(headers) (tuple[str | None, tuple[str, ...]]): Read signature.

    Example:
        >>> from utilities.pydantic.webhook import StripeWebhookField
        >>> hasattr(StripeWebhookField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Signed webhook from Stripe, as it was received",
        "signature_header": HTTPHeader.STRIPE_SIGNATURE,
    }

    def read_signature(self, headers: dict[str, str]) -> tuple[str | None, tuple[str, ...]]:
        """Read signature.

        Args:
            headers (dict[str, str]): Header values for the exchange.

        Returns:
            tuple[str | None, tuple[str, ...]]: Read signature result for StripeWebhookField.

        Raises:
            None.
        """
        header = headers.get(self.rules["signature_header"].lower(), "")
        parts = [part.strip().partition("=") for part in header.split(",")]
        timestamp = next((value for name, _, value in parts if name == "t"), "")
        return timestamp, tuple(value for name, _, value in parts if name == "v1")
