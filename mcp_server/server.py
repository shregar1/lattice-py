"""Define MCP server for server.

Import MCPServer from mcp_server.server.

Class:
    MCPServer: Define MCP server for server.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.server import MCPServer
    >>> callable(MCPServer.build)
    True
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any
from urllib.parse import urlsplit

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import ProviderTokenVerifier
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from mcp.server.lowlevel import Server
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import CallToolRequestParams, CallToolResult, ListToolsResult, PaginatedRequestParams
from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from configurations.auth.agent import AgentConfiguration
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.http import HTTPMethod, HTTPStatus
from constants.layer.utility import Utility
from constants.mcp import MCP
from constants.middleware.agent import AgentAccess
from dependencies.utility import UtilityDependency
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.auth import GrantToken, SignInProvider
from mcp_server.backend import Backend
from mcp_server.sign_in import SignInPage
from mcp_server.tools import ToolCatalog


# Gives one agent's tools to AI apps over MCP. Run one server for each agent.
class MCPServer:
    """Define MCP server for server.

    Attributes:
        setting (MCPSettingDTO): Setting.
        backend (Backend): Backend.
        catalog (ToolCatalog): Catalog.
        provider (SignInProvider): Provider.
        page (SignInPage): Page.

    Methods:
        build() (Starlette): Build MCP server.

    Example:
        >>> from mcp_server.server import MCPServer
        >>> callable(MCPServer.build)
        True
    """

    def __init__(
        self,
        setting: MCPSettingDTO,
        backend: Backend,
        agent_configuration: AgentConfiguration | None = None,
        *,
        code_redis: Redis | None = None,
        document_read: bool = False,
    ) -> None:
        """Initialize MCPServer.

        Args:
            setting (MCPSettingDTO): Setting.
            backend (Backend): Backend.
            agent_configuration (AgentConfiguration | None): Agent configuration.
            code_redis (Redis | None): Code redis.
            document_read (bool): Document read.

        Returns:
            None.

        Raises:
            None.
        """
        self.setting = setting
        configuration = agent_configuration or AgentConfiguration.get_instance()
        credential = self._credential(configuration)
        self.backend = backend
        self.catalog = ToolCatalog(
            agent=setting.agent,
            agent_tool_utility=UtilityDependency(Utility.AGENT_TOOL).resolve(
                agent_configuration=configuration
            ),
            backend=self.backend,
            apis=(*AgentAccess.APIS, DOCUMENT_METADATA) if document_read else AgentAccess.APIS,
        )
        self.provider = SignInProvider(setting, code_redis=code_redis)
        self.page = SignInPage(
            provider=self.provider,
            backend=self.backend,
            access=credential.access,
            areas=sorted(credential.tags),
        )

    def build(self) -> Starlette:
        """Build MCP server.

        Args:
            None.

        Returns:
            Starlette: App returned to the caller.

        Raises:
            None.
        """
        server: Server[Any] = Server(
            MCP.NAME,
            title=MCP.TITLE,
            instructions=MCP.INSTRUCTIONS,
            lifespan=self._lifespan,
            on_list_tools=self._list_tools,
            on_call_tool=self._call_tool,
        )
        public = urlsplit(self.setting.public_url)
        app = server.streamable_http_app(
            streamable_http_path=MCP.PATH,
            # Tool calls are stateless. Multi-worker sign-in needs shared code storage.
            stateless_http=True,
            json_response=True,
            transport_security=TransportSecuritySettings(
                allowed_hosts=[public.netloc],
                allowed_origins=[self.setting.public_url],
            ),
            auth=AuthSettings(
                issuer_url=self.setting.public_url,
                resource_server_url=self.setting.resource,
                validate_token_resource=True,
                required_scopes=[MCP.SCOPE],
                client_registration_options=ClientRegistrationOptions(
                    enabled=True,
                    valid_scopes=[MCP.SCOPE],
                    default_scopes=[MCP.SCOPE],
                ),
            ),
            auth_server_provider=self.provider,
            token_verifier=ProviderTokenVerifier(self.provider),
            custom_starlette_routes=[
                self.page.route,
                Route(MCP.HEALTH_PATH, self._health, methods=[HTTPMethod.GET]),
            ],
        )
        app.add_exception_handler(RedisError, self._code_store_unavailable)
        return app

    @asynccontextmanager
    async def _lifespan(self, _: Server[Any]) -> AsyncIterator[dict[str, Any]]:
        """Return lifespan for MCPServer.

        Args:
            _ (Server[Any]): _.

        Returns:
            AsyncIterator[dict[str, Any]]: Values yielded during lifespan.

        Raises:
            None.
        """
        try:
            yield {}
        finally:
            await self.backend.aclose()

    @staticmethod
    async def _code_store_unavailable(_: Request, exc: RedisError) -> JSONResponse:
        """Return code store unavailable for MCPServer.

        Args:
            _ (Request): _.
            exc (RedisError): Exception being handled.

        Returns:
            JSONResponse: Code store unavailable result for MCPServer.

        Raises:
            None.
        """
        return JSONResponse(
            {"error": "temporarily_unavailable"},
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            headers={"cache-control": "no-store"},
        )

    def _credential(self, configuration: AgentConfiguration) -> Any:
        # Better to stop here than to have every call refused later.
        """Return credential for MCPServer.

        Args:
            configuration (AgentConfiguration): Configuration.

        Returns:
            Any: Credential returned to the caller.

        Raises:
            RuntimeError: Self.setting.agent is not in configs/auth/agent/config.json. The key of self.setting.agent does not match its hash. The MCP server's key does not match its hash.
        """
        config = configuration.config
        credential = config.agents.get(self.setting.agent)
        key_utility = UtilityDependency(Utility.KEY).resolve()
        if credential is None or config.mcp_key_hash is None:
            raise RuntimeError(f"{self.setting.agent} is not in configs/auth/agent/config.json")
        if not key_utility.matches(key=self.setting.agent_key, key_hash=credential.key_hash):
            raise RuntimeError(f"The key of {self.setting.agent} does not match its hash")
        if not key_utility.matches(key=self.setting.mcp_key, key_hash=config.mcp_key_hash):
            raise RuntimeError("The MCP server's key does not match its hash")
        return credential

    async def _list_tools(self, _: Any, __: PaginatedRequestParams | None) -> ListToolsResult:
        """List tools.

        Args:
            _ (Any): _.
            __ (PaginatedRequestParams | None): __.

        Returns:
            ListToolsResult: List tools result for MCPServer.

        Raises:
            None.
        """
        return ListToolsResult(tools=self.catalog.list(self._grant().user_type))

    async def _call_tool(self, _: Any, params: CallToolRequestParams) -> CallToolResult:
        """Call tool.

        Args:
            _ (Any): _.
            params (CallToolRequestParams): Params.

        Returns:
            CallToolResult: Call tool result for MCPServer.

        Raises:
            None.
        """
        return await self.catalog.call(
            grant=self._grant(),
            name=params.name,
            arguments=params.arguments or {},
        )

    @staticmethod
    def _grant() -> MCPGrantDTO:
        """Return grant for MCPServer.

        Args:
            None.

        Returns:
            MCPGrantDTO: Token grant returned to the caller.

        Raises:
            PermissionError: Nobody is signed in.
        """
        token = get_access_token()
        if not isinstance(token, GrantToken):
            raise PermissionError("Nobody is signed in")
        return token.grant

    @staticmethod
    async def _health(_: Request) -> JSONResponse:
        """Return health for MCPServer.

        Args:
            _ (Request): _.

        Returns:
            JSONResponse: Health result for MCPServer.

        Raises:
            None.
        """
        return JSONResponse({"status": "ok"})
