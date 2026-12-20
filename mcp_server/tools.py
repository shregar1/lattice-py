import json
import re
from collections import Counter
from typing import Any
from urllib.parse import quote

from httpx import Response
from mcp_types import CallToolResult, TextContent, Tool, ToolAnnotations

from constants.api.agent_action import AgentAction
from constants.api.envelope import APIResponseField
from constants.http import HTTPMethod, HTTPStatus
from constants.lookup.user_type import UserType
from constants.mcp import MCP
from constants.middleware.agent import AgentAccess
from dtos.mcp.grant import MCPGrantDTO
from dtos.middleware.api import APIDTO
from mcp_server.backend import Backend, BackendUnavailable
from utilities.agent_tool import AgentToolUtility


class ToolError(Exception):
    pass


# The tools of one agent, made from the API definitions. A person gets those their user type may use.
class ToolCatalog:
    USER_TYPES = tuple(value for name, value in vars(UserType).items() if name.isupper())
    PATH_VALUE = re.compile(r"{(\w+)}")

    def __init__(self, agent: str, agent_tool_utility: AgentToolUtility, backend: Backend) -> None:
        self.backend = backend
        self.apis: dict[str, dict[str, APIDTO]] = {
            user_type: {
                api.operation_id: api
                for api in agent_tool_utility.tools(
                    agent=agent,
                    user_type=user_type,
                )
            }
            for user_type in self.USER_TYPES
        }
        self._check_count(agent)
        self._tools = {
            api.operation_id: self._tool(api) for apis in self.apis.values() for api in apis.values()
        }

    def list(self, user_type: str) -> list[Tool]:
        return [self._tools[name] for name in self.apis.get(user_type, {})]

    async def call(self, grant: MCPGrantDTO, name: str, arguments: dict[str, Any]) -> CallToolResult:
        api = self.apis.get(grant.user_type, {}).get(name)
        if api is None:
            return self._error(f"There is no tool named {name}.")
        try:
            url, values = self._url(api, arguments)
            is_query = api.method == HTTPMethod.GET
            response = await self.backend.call(
                grant=grant,
                method=api.method,
                url=url,
                query=values if is_query else None,
                body=None if is_query else values,
            )
        except ToolError as exc:
            return self._error(str(exc))
        except BackendUnavailable:
            return self._error(f"{MCP.TITLE} cannot be reached right now. Try again in a minute.")
        return self._result(response)

    def _check_count(self, agent: str) -> None:
        for user_type, apis in self.apis.items():
            if len(apis) <= AgentAccess.MAX_TOOLS:
                continue
            areas = Counter(api.tags[0] for api in apis.values())
            raise RuntimeError(
                f"{agent} would give a {user_type} user {len(apis)} tools, and the limit is "
                f"{AgentAccess.MAX_TOOLS}. Give it fewer areas in configs/auth/agent/config.json: "
                + ", ".join(f"{area} has {count}" for area, count in areas.most_common())
            )

    def _tool(self, api: APIDTO) -> Tool:
        is_read = api.agent_access.action == AgentAction.READ
        return Tool(
            name=api.operation_id,
            title=api.summary,
            description=api.description.text(api.user_types),
            input_schema=self._input_schema(api),
            annotations=ToolAnnotations(
                title=api.summary,
                read_only_hint=is_read,
                destructive_hint=api.agent_access.action == AgentAction.DELETE,
                idempotent_hint=is_read,
                open_world_hint=False,
            ),
        )

    def _input_schema(self, api: APIDTO) -> dict[str, Any]:
        schema = api.request_model.model_json_schema()
        # The model's own text is about the code, not about the tool.
        schema.pop("title", None)
        schema.pop("description", None)
        properties = schema.setdefault("properties", {})
        required = list(schema.get("required", []))
        for name in self.PATH_VALUE.findall(api.url):
            properties.setdefault(name, {"type": "string", "description": self._path_text(name)})
            if name not in required:
                required.append(name)
        if required:
            schema["required"] = required
        return schema

    @staticmethod
    def _path_text(name: str) -> str:
        subject = name.removesuffix("_urn").replace("_", " ")
        if name == "urn":
            return "The URN of the record"
        return f"The URN of the {subject}" if name.endswith("_urn") else f"The {subject}"

    def _url(self, api: APIDTO, arguments: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        values = dict(arguments)
        declared = api.request_model.model_fields
        url = api.url
        for name in self.PATH_VALUE.findall(api.url):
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

    def _result(self, response: Response) -> CallToolResult:
        body = Backend.body(response)
        if response.status_code >= HTTPStatus.BAD_REQUEST:
            return self._error(self._reason(response, body))
        text = json.dumps(
            body.get(APIResponseField.DATA, body),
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
        return CallToolResult(content=[TextContent(text=message)], is_error=True)
