from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from httpx import AsyncClient, HTTPError, Response

from constants.http import HTTPHeader, HTTPMethod
from constants.mcp import MCP
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from startup import logger


class SignInRefused(Exception):
    pass


class BackendUnavailable(Exception):
    pass


# The only place that talks to the backend. Both keys go with every call.
# Extend it with a sign_in that calls the project's own login API.
class Backend(ABC):
    def __init__(self, setting: MCPSettingDTO, client: AsyncClient | None = None) -> None:
        self.setting = setting
        self.client = client or AsyncClient(
            base_url=setting.backend_url,
            timeout=MCP.BACKEND_TIMEOUT_SECONDS,
            follow_redirects=False,
        )

    # Raises SignInRefused with the text to show, or BackendUnavailable.
    @abstractmethod
    async def sign_in(self, email: str, password: str, ip_address: str | None) -> MCPGrantDTO:
        pass

    async def call(
        self,
        grant: MCPGrantDTO,
        method: str,
        url: str,
        query: Mapping[str, Any] | None = None,
        body: Mapping[str, Any] | None = None,
    ) -> Response:
        return await self.send(
            method=method,
            url=url,
            headers={HTTPHeader.AUTHORIZATION: f"Bearer {grant.access_token}"},
            params=query,
            json=body,
        )

    async def send(self, method: str, url: str, headers: Mapping[str, str], **options: Any) -> Response:
        sent = {
            HTTPHeader.X_AGENT: self.setting.agent,
            HTTPHeader.X_AGENT_KEY: self.setting.agent_key,
            HTTPHeader.X_MCP_KEY: self.setting.mcp_key,
            **headers,
        }
        if method != HTTPMethod.GET:
            sent[HTTPHeader.IDEMPOTENCY_KEY] = str(uuid4())
        try:
            return await self.client.request(method, url, headers=sent, **options)
        except HTTPError as exc:
            logger.error("The backend could not be reached: {}", type(exc).__name__)
            raise BackendUnavailable from exc
        finally:
            # One person's login cookie must never go with another person's call.
            self.client.cookies.clear()

    @staticmethod
    def body(response: Response) -> dict[str, Any]:
        try:
            body = response.json()
        except ValueError:
            return {}
        return body if isinstance(body, dict) else {}
