"""Define tools mcp server types.

Import ToolError, ToolCatalog from mcp_server.tools.

Class:
    ToolError: Report a tool failure.
    ToolCatalog: Define tool catalog behavior for IMCPServer.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.tools import ToolError
    >>> ToolError.__name__
    'ToolError'
"""

import json
from collections import Counter
from typing import Any
from urllib.parse import quote

from httpx import Response
from mcp_types import CallToolResult, TextContent, Tool, ToolAnnotations
from pydantic import ValidationError

from constants.api.definition.metadata import DOCUMENT_METADATA, MetadataRequestDTO
from constants.api.envelope import APIResponseField
from constants.api.status import APIStatus
from constants.http import HTTPMethod, HTTPStatus
from constants.lookup.user_type import UserType
from constants.mcp import MCP
from constants.mcp_definition import MCPDefinition
from constants.middleware.agent import AgentAccess
from dependencies.dto import dto_type
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.tool import MCPDTO
from dtos.middleware.api import APIDTO
from dtos.response.document.upload import UploadDocumentResponseDTO
from mcp_server.abstraction import IMCPServer
from mcp_server.backend import Backend, BackendUnavailable
from utilities.agent_tool import AgentToolUtility


class ToolError(Exception):
    """Report a tool failure.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from mcp_server.tools import ToolError
        >>> ToolError.__name__
        'ToolError'
    """


# The tools of one agent, made from the API definitions. A person gets those their user type may use.
class ToolCatalog(IMCPServer):
    """Define tool catalog behavior for IMCPServer.

    Attributes:
        USER_TYPES (tuple): Named value for user types.
        backend (Backend): Backend.
        apis (dict[str, dict[str, APIDTO]]): Apis.

    Methods:
        list(user_type) (list[Tool]): List tool catalog.
        call(grant, name, arguments) (CallToolResult): Call tool catalog.

    Example:
        >>> from mcp_server.tools import ToolCatalog
        >>> hasattr(ToolCatalog, "USER_TYPES")
        True
    """

    USER_TYPES = tuple(value for name, value in vars(UserType).items() if name.isupper())

    def __init__(
        self,
        agent: str,
        agent_tool_utility: AgentToolUtility,
        backend: Backend,
        *,
        apis: tuple[APIDTO, ...] = AgentAccess.APIS,
    ) -> None:
        """Initialize ToolCatalog.

        Args:
            agent (str): Agent.
            agent_tool_utility (AgentToolUtility): Injected agent tool utility.
            backend (Backend): Backend.
            apis (tuple[APIDTO, ...]): Apis.

        Returns:
            None.

        Raises:
            None.
        """
        self.backend = backend
        self.apis: dict[str, dict[str, APIDTO]] = {
            user_type: {
                api.operation_id: api
                for api in agent_tool_utility.tools(
                    agent=agent,
                    user_type=user_type,
                    apis=apis,
                )
            }
            for user_type in self.USER_TYPES
        }
        self._check_count(agent)
        visible = {name: api for apis in self.apis.values() for name, api in apis.items()}
        self._tools = {name: self._tool(MCPDefinition.from_api(api)) for name, api in visible.items()}

    def list(self, user_type: str) -> list[Tool]:
        """List tool catalog.

        Args:
            user_type (str): User type.

        Returns:
            list[Tool]: List result for ToolCatalog.

        Raises:
            None.
        """
        return [self._tools[name] for name in self.apis.get(user_type, {})]

    async def call(self, grant: MCPGrantDTO, name: str, arguments: dict[str, Any]) -> CallToolResult:
        """Call tool catalog.

        Args:
            grant (MCPGrantDTO): Grant.
            name (str): Name that identifies the requested item.
            arguments (dict[str, Any]): Arguments.

        Returns:
            CallToolResult: Call result for ToolCatalog.

        Raises:
            None.
        """
        api = self.apis.get(grant.user_type, {}).get(name)
        if api is None:
            return self._error(f"There is no tool named {name}.")
        try:
            if api is DOCUMENT_METADATA:
                arguments = dto_type(MetadataRequestDTO).model_validate(arguments).model_dump(mode="json")
            url, values = self._url(api, arguments)
            is_query = api.method == HTTPMethod.GET
            response = await self.backend.call(
                grant=grant,
                method=api.method,
                url=url,
                query=values if is_query else None,
                body=None if is_query else values,
            )
        except ValidationError:
            return self._error("Supply exactly one document UUID as urn.")
        except ToolError as exc:
            return self._error(str(exc))
        except BackendUnavailable:
            return self._error(f"{MCP.TITLE} cannot be reached right now. Try again in a minute.")
        if api is DOCUMENT_METADATA and response.status_code == api.status_code:
            body = Backend.body(response) or {}
            try:
                metadata = dto_type(UploadDocumentResponseDTO).model_validate(body.get("data"))
            except ValidationError:
                return self._error("The backend returned invalid document metadata.")
            if metadata.urn != arguments["urn"]:
                return self._error("The backend returned a different document.")
        return self._result(response, api.status_code)

    def _check_count(self, agent: str) -> None:
        """Check count.

        Args:
            agent (str): Agent.

        Returns:
            None.

        Raises:
            RuntimeError: The operation cannot complete in the current state.
        """
        for user_type, apis in self.apis.items():
            if len(apis) <= AgentAccess.MAX_TOOLS:
                continue
            areas = Counter(api.tags[0] for api in apis.values())
            raise RuntimeError(
                f"{agent} would give a {user_type} user {len(apis)} tools, and the limit is "
                f"{AgentAccess.MAX_TOOLS}. Give it fewer areas in configs/auth/agent/config.json: "
                + ", ".join(f"{area} has {count}" for area, count in areas.most_common())
            )

    @staticmethod
    def _tool(tool: MCPDTO) -> Tool:
        """Return tool for ToolCatalog.

        Args:
            tool (MCPDTO): Tool.

        Returns:
            Tool: Tool result for ToolCatalog.

        Raises:
            None.
        """
        return Tool(
            name=tool.name,
            title=tool.title,
            description=tool.description,
            input_schema=tool.input_schema,
            annotations=ToolAnnotations(
                title=tool.title,
                read_only_hint=tool.read_only_hint,
                destructive_hint=tool.destructive_hint,
                idempotent_hint=tool.idempotent_hint,
                open_world_hint=tool.open_world_hint,
            ),
        )

    def _url(self, api: APIDTO, arguments: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Return url for ToolCatalog.

        Args:
            api (APIDTO): Api.
            arguments (dict[str, Any]): Arguments.

        Returns:
            tuple[str, dict[str, Any]]: Url result for ToolCatalog.

        Raises:
            ToolError: Name is needed.
        """
        values = dict(arguments)
        declared = api.request_model.model_fields
        url = api.url
        for name in MCPDefinition.PATH_VALUE.findall(api.url):
            value = values.get(name)
            # "." and ".." would point the call at another API.
            if value is None or str(value).strip() in {"", ".", ".."}:
                raise ToolError(f"{name} is needed.")
            url = url.replace(f"{{{name}}}", quote(str(value), safe=""))
            if api.method == HTTPMethod.GET or name not in declared:
                del values[name]
        if api.method == HTTPMethod.GET:
            values = {name: value for name, value in values.items() if value is not None}
        return url, values

    def _result(self, response: Response, expected_status: int) -> CallToolResult:
        """Return result for ToolCatalog.

        Args:
            response (Response): Response sent to the caller.
            expected_status (int): Expected status.

        Returns:
            CallToolResult: Result result for ToolCatalog.

        Raises:
            None.
        """
        if response.status_code >= HTTPStatus.BAD_REQUEST:
            return self._error(self._reason(response, Backend.body(response) or {}))
        if not response.is_success or response.status_code != expected_status:
            return self._error(f"Unexpected backend status {response.status_code}.")
        if response.status_code == HTTPStatus.NO_CONTENT and not response.content:
            return CallToolResult(content=[TextContent(text="null")])
        body = Backend.body(response)
        if (
            response.status_code == HTTPStatus.NO_CONTENT
            or body is None
            or body.get(APIResponseField.STATUS) != APIStatus.SUCCESS
            or APIResponseField.DATA not in body
        ):
            return self._error("The backend returned an invalid success response.")
        text = json.dumps(
            body[APIResponseField.DATA],
            ensure_ascii=False,
            separators=(",", ":"),
            default=str,
        )
        if len(text) > MCP.MAX_RESULT_CHARACTERS:
            text = (
                f"{text[: MCP.MAX_RESULT_CHARACTERS]}\n\n"
                f"[Cut after {MCP.MAX_RESULT_CHARACTERS} of {len(text)} characters, so this is not "
                "complete. Ask for fewer records, with a smaller limit or a filter.]"
            )
        return CallToolResult(content=[TextContent(text=text)])

    @staticmethod
    def _reason(response: Response, body: dict[str, Any]) -> str:
        """Return reason for ToolCatalog.

        Args:
            response (Response): Response sent to the caller.
            body (dict[str, Any]): Payload supplied by the caller.

        Returns:
            str: Reason result for ToolCatalog.

        Raises:
            None.
        """
        if response.status_code == HTTPStatus.UNAUTHORIZED:
            return f"The sign-in has ended. Ask the person to connect {MCP.TITLE} again."
        if response.status_code == HTTPStatus.TOO_MANY_REQUESTS:
            wait = response.headers.get("retry-after", "60")
            return f"Too many calls. Wait {wait} seconds and try again."
        if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR:
            return f"{MCP.TITLE} could not complete this call. Nothing more is known about the reason."
        message: str | None = body.get(APIResponseField.RESPONSE_MESSAGE)
        errors = body.get(APIResponseField.ERRORS)
        detail = f" {json.dumps(errors, ensure_ascii=False, default=str)[:2000]}" if errors else ""
        return f"Refused with status {response.status_code}: {message or 'no reason given'}{detail}"

    @staticmethod
    def _error(message: str) -> CallToolResult:
        """Return error for ToolCatalog.

        Args:
            message (str): Message associated with the operation.

        Returns:
            CallToolResult: Error result for ToolCatalog.

        Raises:
            None.
        """
        return CallToolResult(content=[TextContent(text=message)], is_error=True)
