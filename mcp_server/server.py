from typing import Any
from urllib.parse import urlsplit

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import ProviderTokenVerifier
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from mcp.server.lowlevel import Server
from mcp.server.transport_security import TransportSecuritySettings
from mcp_types import CallToolRequestParams, CallToolResult, ListToolsResult, PaginatedRequestParams
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from configurations.auth.agent import AgentConfiguration
from constants.http import HTTPMethod
from constants.mcp import MCP
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.auth import GrantToken, SignInProvider
from mcp_server.backend import Backend
from mcp_server.sign_in import SignInPage
from mcp_server.tools import ToolCatalog
from utilities.agent_key import AgentKeyUtility
from utilities.agent_tool import AgentToolUtility


# Gives one agent's tools to AI apps over MCP. Run one server for each agent.
class MCPServer:
    def __init__(
        self,
        setting: MCPSettingDTO,
        backend: Backend,
        agent_configuration: AgentConfiguration | None = None,
    ) -> None:
        self.setting = setting
        configuration = agent_configuration or AgentConfiguration.get_instance()
        credential = self._credential(configuration)
        self.backend = backend
        self.catalog = ToolCatalog(
            agent=setting.agent,
            agent_tool_utility=AgentToolUtility(agent_configuration=configuration),
            backend=self.backend,
        )
        self.provider = SignInProvider(setting)
        self.page = SignInPage(
            provider=self.provider,
            backend=self.backend,
            access=credential.access,
            areas=sorted(credential.tags),
        )

    def build(self) -> Starlette:
        server: Server[Any] = Server(
            MCP.NAME,
            title=MCP.TITLE,
            instructions=MCP.INSTRUCTIONS,
            on_list_tools=self._list_tools,
            on_call_tool=self._call_tool,
        )
        public = urlsplit(self.setting.public_url)
        return server.streamable_http_app(
            streamable_http_path=MCP.PATH,
            # Nothing is kept between calls, so any copy of the server can answer.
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

    def _credential(self, configuration: AgentConfiguration) -> Any:
        # Better to stop here than to have every call refused later.
        config = configuration.config
        credential = config.agents.get(self.setting.agent)
        key_utility = AgentKeyUtility()
        if credential is None or config.mcp_key_hash is None:
            raise RuntimeError(f"{self.setting.agent} is not in configs/auth/agent/config.json")
        if not key_utility.matches(key=self.setting.agent_key, key_hash=credential.key_hash):
            raise RuntimeError(f"The key of {self.setting.agent} does not match its hash")
        if not key_utility.matches(key=self.setting.mcp_key, key_hash=config.mcp_key_hash):
            raise RuntimeError("The MCP server's key does not match its hash")
        return credential

    async def _list_tools(self, _: Any, __: PaginatedRequestParams | None) -> ListToolsResult:
        return ListToolsResult(tools=self.catalog.list(self._grant().user_type))

    async def _call_tool(self, _: Any, params: CallToolRequestParams) -> CallToolResult:
        return await self.catalog.call(
            grant=self._grant(),
            name=params.name,
            arguments=params.arguments or {},
        )

    @staticmethod
    def _grant() -> MCPGrantDTO:
        token = get_access_token()
        if not isinstance(token, GrantToken):
            raise PermissionError("Nobody is signed in")
        return token.grant

    @staticmethod
    async def _health(_: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})
