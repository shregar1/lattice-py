"""Define simulation client behavior for ISimulationUtility.

Import SimulationClient from utilities.simulation.client.

Class:
    SimulationClient: Define simulation client behavior for ISimulationUtility.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.simulation.client import SimulationClient
    >>> hasattr(SimulationClient, "BASE_URL")
    True
"""

import warnings
from collections.abc import Mapping
from typing import Any, Final, Self
from urllib.parse import quote
from uuid import uuid4

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient, Response
from starlette.exceptions import StarletteDeprecationWarning

from constants.http.header import HTTPHeader
from constants.http.method import HTTPMethod
from dtos.middleware import APIDTO
from utilities.hmac import DeviceHMAC
from utilities.simulation.abstraction import ISimulationUtility

with warnings.catch_warnings():
    warnings.simplefilter("ignore", StarletteDeprecationWarning)
    from starlette.testclient import TestClient, WebSocketTestSession


# TestClient runs the app's startup and shutdown and carries WebSockets; ASGITransport carries HTTP.
# Both use one event loop, because a database connection only works on the loop that opened it.
class SimulationClient(ISimulationUtility):
    """Define simulation client behavior for ISimulationUtility.

    Attributes:
        BASE_URL (Final[str]): Named value for base url.
        CALLER (Final[tuple[str, int]]): Named value for caller.
        READ_METHODS (Final[tuple[str, ...]]): Named value for read methods.

    Methods:
        call(api, path_params=None, query=None, headers=None, body=None, files=None) (Response): Call simulation client.
        websocket(api, path_params=None, headers=None) (WebSocketTestSession): Return websocket for SimulationClient.
        url(api, path_params) (str): Return url for SimulationClient.

    Example:
        >>> from utilities.simulation.client import SimulationClient
        >>> hasattr(SimulationClient, "BASE_URL")
        True
    """

    BASE_URL: Final[str] = "http://testserver"
    CALLER: Final[tuple[str, int]] = ("127.0.0.1", 50000)
    READ_METHODS: Final[tuple[str, ...]] = (HTTPMethod.GET, HTTPMethod.HEAD, HTTPMethod.OPTIONS)

    def __init__(self, app: FastAPI) -> None:
        """Initialize SimulationClient with app.

        Args:
            app (FastAPI): Application that owns the request lifecycle.

        Returns:
            None.

        Raises:
            None.
        """
        self._device = DeviceHMAC.from_env().issue()
        self._sockets = TestClient(app, base_url=self.BASE_URL, client=self.CALLER)
        self._http = AsyncClient(
            transport=ASGITransport(app=app, client=self.CALLER),
            base_url=self.BASE_URL,
        )

    def __enter__(self) -> Self:
        """Acquire the resources for the managed block.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            None.
        """
        self._sockets.__enter__()
        return self

    def __exit__(self, *error: object) -> None:
        """Release the resources held by the managed block.

        Args:
            error (object): Failure to report or translate.

        Returns:
            None.

        Raises:
            None.
        """
        self._sockets.portal.call(self._http.aclose)
        self._sockets.__exit__(*error)

    def call(
        self,
        api: APIDTO,
        path_params: Mapping[str, Any] | None = None,
        query: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
        body: Any = None,
        files: dict[str, tuple[str, bytes, str]] | None = None,
    ) -> Response:
        """Call simulation client.

        Args:
            api (APIDTO): Api.
            path_params (Mapping[str, Any] | None): Path params.
            query (Mapping[str, Any] | None): Query.
            headers (Mapping[str, str] | None): Header values for the exchange.
            body (Any): Payload supplied by the caller.
            files (dict[str, tuple[str, bytes, str]] | None): Files.

        Returns:
            Response: Call result for SimulationClient.

        Raises:
            None.
        """
        return self._sockets.portal.call(
            self._send,
            api.method,
            self.url(api, path_params or {}),
            query,
            self._headers(api, headers or {}),
            body,
            files,
        )

    def websocket(
        self,
        api: APIDTO,
        path_params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> WebSocketTestSession:
        """Return websocket for SimulationClient.

        Args:
            api (APIDTO): Api.
            path_params (Mapping[str, Any] | None): Path params.
            headers (Mapping[str, str] | None): Header values for the exchange.

        Returns:
            WebSocketTestSession: Websocket result for SimulationClient.

        Raises:
            None.
        """
        return self._sockets.websocket_connect(
            self.url(api, path_params or {}),
            headers=self._headers(api, headers or {}),
        )

    @staticmethod
    def url(api: APIDTO, path_params: Mapping[str, Any]) -> str:
        """Return url for SimulationClient.

        Args:
            api (APIDTO): Api.
            path_params (Mapping[str, Any]): Path params.

        Returns:
            str: Url result for SimulationClient.

        Raises:
            None.
        """
        return api.url.format_map({name: quote(str(value), safe="") for name, value in path_params.items()})

    async def _send(
        self,
        method: str,
        url: str,
        query: Mapping[str, Any] | None,
        headers: dict[str, str],
        body: Any,
        files: dict[str, tuple[str, bytes, str]] | None,
    ) -> Response:
        """Send simulation client.

        Args:
            method (str): HTTP verb for the operation.
            url (str): Destination or resource address.
            query (Mapping[str, Any] | None): Query.
            headers (dict[str, str]): Header values for the exchange.
            body (Any): Payload supplied by the caller.
            files (dict[str, tuple[str, bytes, str]] | None): Files.

        Returns:
            Response: Response returned to the caller.

        Raises:
            None.
        """
        response = await self._http.request(
            method=method,
            url=url,
            params=query,
            headers=headers,
            **({"files": files, "data": body} if files else {"json": body}),
        )
        # One caller's login cookie must not sign in the next one.
        self._http.cookies.clear()
        return response

    def _headers(self, api: APIDTO, headers: Mapping[str, str]) -> dict[str, str]:
        """Return headers for SimulationClient.

        Args:
            api (APIDTO): Api.
            headers (Mapping[str, str]): Header values for the exchange.

        Returns:
            dict[str, str]: Headers result for SimulationClient.

        Raises:
            None.
        """
        generated = {
            HTTPHeader.X_REFERENCE_ID: str(uuid4()),
            HTTPHeader.X_DEVICE_FINGERPRINT: self._device,
        }
        if api.method not in self.READ_METHODS:
            generated[HTTPHeader.IDEMPOTENCY_KEY] = str(uuid4())
        return {**generated, **headers}
