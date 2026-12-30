"""Provide reusable webhook operations.

Import WebhookUtility from utilities.webhook.

Class:
    WebhookUtility: Provide reusable webhook operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.webhook import WebhookUtility
    >>> hasattr(WebhookUtility, "SIGNATURE_HEADER")
    True
"""

import httpx
import json
import time
from typing import Any

from constants.layer.utility import Utility
from dependencies.utility import UtilityDependency
from utilities.abstraction import IUtility


class WebhookUtility(IUtility):
    """Provide reusable webhook operations.

    Attributes:
        SIGNATURE_HEADER (str): Named value for signature header.
        TIMESTAMP_HEADER (str): Named value for timestamp header.
        timeout_seconds (float): Timeout seconds.
        transport (httpx.AsyncBaseTransport | None): Transport.
        entity (str): Name used to identify the component within its layer.

    Methods:
        post(url, payload, *, headers=None, secret=None) (dict[str, Any]): Return post for WebhookUtility.
        verify(secret, body, timestamp, signature, tolerance_seconds=300) (bool): Verify webhook utility.

    Example:
        >>> from utilities.webhook import WebhookUtility
        >>> hasattr(WebhookUtility, "SIGNATURE_HEADER")
        True
    """

    SIGNATURE_HEADER: str = "x-webhook-signature"
    TIMESTAMP_HEADER: str = "x-webhook-timestamp"

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize WebhookUtility.

        Args:
            timeout_seconds (float): Timeout seconds.
            transport (httpx.AsyncBaseTransport | None): Transport.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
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
        """Return post for WebhookUtility.

        Args:
            url (str): Destination or resource address.
            payload (dict[str, Any]): Payload.
            headers (dict[str, str] | None): Header values for the exchange.
            secret (str | None): Secret.

        Returns:
            dict[str, Any]: Post result for WebhookUtility.

        Raises:
            None.
        """
        body = json.dumps(payload, separators=(",", ":"), default=str)
        request_headers = {"content-type": "application/json", **(headers or {})}
        if secret:
            timestamp = str(int(time.time()))
            request_headers[self.TIMESTAMP_HEADER] = timestamp
            request_headers[self.SIGNATURE_HEADER] = (
                UtilityDependency(Utility.HMAC).resolve().generate(secret, f"{timestamp}.{body}")
            )
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, transport=self.transport) as client:
                response = await client.post(url, content=body, headers=request_headers)
        except httpx.HTTPError as exc:
            # URLs can carry tokens (Slack, Telegram), so only the error type is logged.
            self.logger.error(f"Webhook request failed: {type(exc).__name__}")
            return {"ok": False, "status_code": 0, "body": None, "error": type(exc).__name__}
        try:
            data: Any = response.json()
        except ValueError:
            data = response.text
        return {"ok": response.is_success, "status_code": response.status_code, "body": data}

    def verify(
        self, secret: str, body: str, timestamp: str, signature: str, tolerance_seconds: int = 300
    ) -> bool:
        """Verify webhook utility.

        Args:
            secret (str): Secret.
            body (str): Payload supplied by the caller.
            timestamp (str): Time at which the event was recorded.
            signature (str): Signature.
            tolerance_seconds (int): Tolerance seconds.

        Returns:
            bool: Whether the verify check succeeds.

        Raises:
            None.
        """
        if not timestamp.isdigit() or abs(time.time() - int(timestamp)) > tolerance_seconds:
            return False
        return UtilityDependency(Utility.HMAC).resolve().verify(secret, f"{timestamp}.{body}", signature)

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
