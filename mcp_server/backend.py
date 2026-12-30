"""Define backend mcp server types.

Import SignInRefused, BackendUnavailable, Backend from mcp_server.backend.

Class:
    SignInRefused: Define sign in refused behavior for Exception.
    BackendUnavailable: Define backend unavailable behavior for Exception.
    Backend: Define backend behavior for IMCPServer.
    ExternalLoginBackend: Sign in at an operator-configured URL, then use the API with the resulting bearer token.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.backend import SignInRefused
    >>> SignInRefused.__name__
    'SignInRefused'
"""

import time
from abc import abstractmethod
from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from httpx import AsyncClient, HTTPError, InvalidURL, Request, Response, URL
from pydantic import ValidationError

from constants.http import HTTPHeader, HTTPMethod
from constants.mcp import MCP
from dependencies.dto import dto_type
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.abstraction import IMCPServer
from startup import logger


class SignInRefused(Exception):
    """Define sign in refused behavior for Exception.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from mcp_server.backend import SignInRefused
        >>> SignInRefused.__name__
        'SignInRefused'
    """


class BackendUnavailable(Exception):
    """Define backend unavailable behavior for Exception.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from mcp_server.backend import BackendUnavailable
        >>> BackendUnavailable.__name__
        'BackendUnavailable'
    """


# API requests carry both service keys. Each adapter handles sign-in separately.
class Backend(IMCPServer):
    """Define backend behavior for IMCPServer.

    Attributes:
        setting (MCPSettingDTO): Setting.
        client (bool): Client used to communicate with the underlying service.

    Methods:
        aclose() (None): Process aclose for Backend.
        sign_in(email, password, ip_address) (MCPGrantDTO): Sign in.
        call(grant, method, url, query=None, body=None) (Response): Call backend.
        send(method, url, headers, **options) (Response): Send backend.
        body(response) (dict[str, Any] | None): Return body for Backend.

    Example:
        >>> from mcp_server.backend import Backend
        >>> callable(Backend.aclose)
        True
    """

    def __init__(self, setting: MCPSettingDTO, client: AsyncClient | None = None) -> None:
        """Initialize Backend with setting, client.

        Args:
            setting (MCPSettingDTO): Setting.
            client (AsyncClient | None): Client used to communicate with the underlying service.

        Returns:
            None.

        Raises:
            None.
        """
        self.setting = setting
        self._owns_client = client is None
        self.client = client or AsyncClient(
            base_url=setting.backend_url,
            timeout=MCP.BACKEND_TIMEOUT_SECONDS,
            follow_redirects=False,
        )

    async def aclose(self) -> None:
        """Process aclose for Backend.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        if self._owns_client:
            await self.client.aclose()

    # Raises SignInRefused with the text to show, or BackendUnavailable.
    @abstractmethod
    async def sign_in(self, email: str, password: str, ip_address: str | None) -> MCPGrantDTO:
        """Sign in.

        Args:
            email (str): Email.
            password (str): Secret supplied for credential verification.
            ip_address (str | None): Network address of the peer.

        Returns:
            MCPGrantDTO: Sign in result for Backend.

        Raises:
            None.
        """

    async def call(
        self,
        grant: MCPGrantDTO,
        method: str,
        url: str,
        query: Mapping[str, Any] | None = None,
        body: Mapping[str, Any] | None = None,
    ) -> Response:
        """Call backend.

        Args:
            grant (MCPGrantDTO): Grant.
            method (str): HTTP verb for the operation.
            url (str): Destination or resource address.
            query (Mapping[str, Any] | None): Query.
            body (Mapping[str, Any] | None): Payload supplied by the caller.

        Returns:
            Response: Call result for Backend.

        Raises:
            None.
        """
        return await self.send(
            method=method,
            url=url,
            headers={HTTPHeader.AUTHORIZATION: f"Bearer {grant.access_token}"},
            params=query,
            json=body,
        )

    async def send(self, method: str, url: str, headers: Mapping[str, str], **options: Any) -> Response:
        """Send backend.

        Args:
            method (str): HTTP verb for the operation.
            url (str): Destination or resource address.
            headers (Mapping[str, str]): Header values for the exchange.
            options (Any): Options controlling the operation.

        Returns:
            Response: Send result for Backend.

        Raises:
            BackendUnavailable: The operation reports backend unavailable. When the underlying operation raises HTTPError.
        """
        sent = {
            HTTPHeader.X_REFERENCE_ID: str(uuid4()),
            HTTPHeader.X_AGENT: self.setting.agent,
            HTTPHeader.X_AGENT_KEY: self.setting.agent_key,
            HTTPHeader.X_MCP_KEY: self.setting.mcp_key,
            **headers,
        }
        if self.setting.device_fingerprint:
            sent[HTTPHeader.X_DEVICE_FINGERPRINT] = self.setting.device_fingerprint
        if method != HTTPMethod.GET:
            sent[HTTPHeader.IDEMPOTENCY_KEY] = str(uuid4())
        try:
            # The client's connection pool is shared across users. Never send cookies
            # collected from a concurrent request or follow a redirect with the keys.
            request = self.client.build_request(method, url, headers=sent, **options)
            base = URL(self.setting.backend_url)
            if (request.url.scheme, request.url.host, request.url.port) != (
                base.scheme,
                base.host,
                base.port,
            ):
                raise BackendUnavailable
            request.headers.pop("cookie", None)
            return await self.client.send(request, auth=None, follow_redirects=False)
        except HTTPError as exc:
            logger.error("The backend could not be reached: {}", type(exc).__name__)
            raise BackendUnavailable from exc
        finally:
            # One person's login cookie must never go with another person's call.
            self.client.cookies.clear()

    @staticmethod
    def body(response: Response) -> dict[str, Any] | None:
        """Return body for Backend.

        Args:
            response (Response): Response sent to the caller.

        Returns:
            dict[str, Any] | None: Body result for Backend.

        Raises:
            None.
        """
        media_type = response.headers.get("content-type", "").partition(";")[0].strip().lower()
        if media_type != "application/json" and not media_type.endswith("+json"):
            return None
        try:
            body = response.json()
        except ValueError:
            return None
        return body if isinstance(body, dict) else None


class ExternalLoginBackend(Backend):
    """Sign in at an operator-configured URL, then use the API with the resulting bearer token.

    Attributes:
        login_url (Any): Login url.

    Methods:
        sign_in(email, password, ip_address) (MCPGrantDTO): Sign in.

    Example:
        >>> from mcp_server.backend import ExternalLoginBackend
        >>> from inspect import signature
        >>> 'email' in signature(ExternalLoginBackend.sign_in).parameters
        True
    """

    def __init__(self, setting: MCPSettingDTO, login_url: str, client: AsyncClient | None = None) -> None:
        """Initialize ExternalLoginBackend with setting, login_url, client.

        Args:
            setting (MCPSettingDTO): Setting.
            login_url (str): Login url.
            client (AsyncClient | None): Client used to communicate with the underlying service.

        Returns:
            None.

        Raises:
            None.
        """
        base = self._endpoint(setting.backend_url)
        if login_url.startswith("/") and not login_url.startswith("//"):
            login_url = str(base).rstrip("/") + login_url
        self.login_url = self._endpoint(login_url)
        super().__init__(setting, client)

    @staticmethod
    def _endpoint(value: str) -> URL:
        """Return endpoint for ExternalLoginBackend.

        Args:
            value (str): Value to process.

        Returns:
            URL: Url returned to the caller.

        Raises:
            ValueError: Invalid MCP endpoint. Use an HTTPS endpoint without credentials, query or fragment, or HTTP on loopback.
        """
        try:
            url = URL(value)
        except InvalidURL:
            raise ValueError("Invalid MCP endpoint") from None
        if (
            not url.host
            or url.userinfo
            or url.query
            or url.fragment
            or not (url.scheme == "https" or (url.scheme == "http" and url.host in MCP.LOOPBACK_HOSTS))
        ):
            raise ValueError(
                "Use an HTTPS endpoint without credentials, query or fragment, or HTTP on loopback"
            )
        return url

    async def sign_in(self, email: str, password: str, ip_address: str | None) -> MCPGrantDTO:
        """Sign in.

        Args:
            email (str): Email.
            password (str): Secret supplied for credential verification.
            ip_address (str | None): Network address of the peer.

        Returns:
            MCPGrantDTO: Grant returned to the caller.

        Raises:
            SignInRefused: Enter your email and password. Unable to sign in with those credentials.
            BackendUnavailable: When the underlying operation raises HTTPError. The operation reports backend unavailable. When the underlying operation raises ValidationError.
        """
        if not email or not password:
            raise SignInRefused("Enter your email and password.")
        # Do not carry backend keys, session cookies or default client credentials to the identity service.
        request = Request(
            HTTPMethod.POST,
            self.login_url,
            json={"email": email, "password": password, "agent": self.setting.agent},
        )
        try:
            response = await self.client.send(request, auth=None, follow_redirects=False)
        except HTTPError:
            raise BackendUnavailable from None
        finally:
            self.client.cookies.clear()
        if response.status_code in (400, 401, 403, 422):
            raise SignInRefused("Unable to sign in with those credentials.")
        body = self.body(response)
        if response.status_code != 200 or not body or body.get("status") != "SUCCESS":
            raise BackendUnavailable
        try:
            grant = dto_type(MCPGrantDTO).model_validate(body.get("data"), strict=True)
        except ValidationError:
            raise BackendUnavailable from None
        if (
            grant.expires_at <= time.time()
            or not grant.user_urn.strip()
            or not grant.user_type.strip()
            or not grant.access_token.isascii()
            or not grant.access_token.isprintable()
            or " " in grant.access_token
        ):
            raise BackendUnavailable
        return grant
