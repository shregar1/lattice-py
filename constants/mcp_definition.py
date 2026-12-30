"""Define an MCP tool from an API already authorized for the agent.

Import MCPDefinition from constants.mcp_definition.

Class:
    MCPDefinition: Define an MCP tool from an API already authorized for the agent.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.mcp_definition import MCPDefinition
    >>> hasattr(MCPDefinition, "PATH_VALUE")
    True
"""

import re
from typing import Any

from constants.api.agent_action import AgentAction
from dependencies.dto import dto_type
from dtos.mcp.tool import MCPDTO
from dtos.middleware.api import APIDTO


class MCPDefinition:
    """Define an MCP tool from an API already authorized for the agent.

    Attributes:
        PATH_VALUE (Any): Named value for path value.

    Methods:
        from_api(api) (MCPDTO): Construct the result from api.

    Example:
        >>> from constants.mcp_definition import MCPDefinition
        >>> hasattr(MCPDefinition, "PATH_VALUE")
        True
    """

    PATH_VALUE = re.compile(r"{(\w+)}")

    @classmethod
    def from_api(cls, api: APIDTO) -> MCPDTO:
        """Construct the result from api.

        Args:
            api (APIDTO): Api.

        Returns:
            MCPDTO: From api result for MCPDefinition.

        Raises:
            None.
        """
        is_read = api.agent_access.action == AgentAction.READ
        return dto_type(MCPDTO)(
            name=api.operation_id,
            title=api.summary,
            description=api.description.text(api.user_types),
            input_schema=cls._input_schema(api),
            read_only_hint=is_read,
            destructive_hint=api.agent_access.action == AgentAction.DELETE,
            idempotent_hint=is_read,
            open_world_hint=False,
        )

    @classmethod
    def _input_schema(cls, api: APIDTO) -> dict[str, Any]:
        """Derive the tool input schema from the API request model.

        Args:
            api (APIDTO): Api.

        Returns:
            dict[str, Any]: Schema returned to the caller.

        Raises:
            None.
        """
        schema = api.request_model.model_json_schema()
        # The model's own text is about the code, not about the tool.
        schema.pop("title", None)
        schema.pop("description", None)
        properties = schema.setdefault("properties", {})
        required = list(schema.get("required", []))
        for name in cls.PATH_VALUE.findall(api.url):
            properties.setdefault(name, {"type": "string", "description": cls._path_text(name)})
            if name not in required:
                required.append(name)
        if required:
            schema["required"] = required
        return schema

    @staticmethod
    def _path_text(name: str) -> str:
        """Return path text for MCPDefinition.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            str: Path text result for MCPDefinition.

        Raises:
            None.
        """
        subject = name.removesuffix("_urn").replace("_", " ")
        if name == "urn":
            return "The URN of the record"
        return f"The URN of the {subject}" if name.endswith("_urn") else f"The {subject}"
