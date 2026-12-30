"""Define the common interface for utilities.payments.

Extend GatewayResult when adding implementations to utilities.payments.

Class:
    GatewayResult: Define gateway result behavior for TypedDict.
    IPaymentGatewayUtility: Define the shared payment gateway utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.payments.abstraction import GatewayResult
    >>> GatewayResult.__name__
    'GatewayResult'
"""

import httpx
from abc import abstractmethod
from typing import Any, TypedDict

from utilities.abstraction import IUtility


class GatewayResult(TypedDict):
    """Define gateway result behavior for TypedDict.

    Attributes:
        ok (bool): Ok.
        status_code (int): HTTP status sent to the caller.
        body (dict[str, Any]): Payload supplied by the caller.

    Methods:
        None.

    Example:
        >>> from utilities.payments.abstraction import GatewayResult
        >>> GatewayResult.__name__
        'GatewayResult'
    """

    ok: bool
    status_code: int
    body: dict[str, Any]


class IPaymentGatewayUtility(IUtility):
    """Define the shared payment gateway utility contract.

    Attributes:
        provider (str): Provider.
        entity (str): Name used to identify the component within its layer.

    Methods:
        is_configured() (bool): Check whether is configured.

    Example:
        >>> from utilities.payments.abstraction import IPaymentGatewayUtility
        >>> callable(IPaymentGatewayUtility.is_configured)
        True
    """

    provider: str = ""

    @abstractmethod
    def is_configured(self) -> bool:
        """Check whether is configured.

        Args:
            None.

        Returns:
            bool: Whether the configured condition holds.

        Raises:
            None.
        """

    async def _http_request(self, method, url, *, timeout_seconds, **kwargs):
        """Return http request for IPaymentGatewayUtility.

        Args:
            method (str): HTTP verb for the operation.
            url (str): Destination or resource address.
            timeout_seconds (Any): Timeout seconds.
            kwargs (dict): Additional keyword arguments.

        Returns:
            Any: Http request result for IPaymentGatewayUtility.

        Raises:
            RuntimeError: Payment gateway is not configured.
        """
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
        """Request json.

        Args:
            method (str): HTTP verb for the operation.
            url (str): Destination or resource address.
            timeout_seconds (float): Timeout seconds.
            kwargs (Any): Additional keyword arguments.

        Returns:
            GatewayResult: Request json result for IPaymentGatewayUtility.

        Raises:
            None.
        """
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
        """Return post json for IPaymentGatewayUtility.

        Args:
            url (str): Destination or resource address.
            payload (dict[str, Any] | None): Payload.
            form (dict[str, Any] | None): Form.
            kwargs (Any): Additional keyword arguments.

        Returns:
            GatewayResult: Post json result for IPaymentGatewayUtility.

        Raises:
            None.
        """
        content = {"data": form} if form is not None else {"json": payload or {}}
        return await self._request_json("POST", url, **content, **kwargs)

    async def _get_json(self, url: str, **kwargs: Any) -> GatewayResult:
        """Get json.

        Args:
            url (str): Destination or resource address.
            kwargs (Any): Additional keyword arguments.

        Returns:
            GatewayResult: Get json result for IPaymentGatewayUtility.

        Raises:
            None.
        """
        return await self._request_json("GET", url, **kwargs)

    @staticmethod
    def _matches_order(
        order: dict[str, Any],
        amount: int | None,
        currency: str | None,
        *,
        amount_field: str = "amount",
    ) -> bool:
        """Return matches order for IPaymentGatewayUtility.

        Args:
            order (dict[str, Any]): Order.
            amount (int | None): Amount.
            currency (str | None): Currency.
            amount_field (str): Amount field.

        Returns:
            bool: Whether the matches order check succeeds.

        Raises:
            None.
        """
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
        """Return failure for IPaymentGatewayUtility.

        Args:
            result (GatewayResult): Result.

        Returns:
            dict[str, Any]: Failure result for IPaymentGatewayUtility.

        Raises:
            None.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
