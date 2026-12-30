"""Test mcp definition behavior.

Run these cases with python -m pytest tests/test_mcp_definition.py.

Class:
    None.

Method:
    test_mcp_definitions_preserve_api_metadata() (None): Verify that mcp definitions preserve api metadata.

Var:
    None.

Example:
    None.
"""

from constants.api.agent_action import AgentAction
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.mcp_definition import MCPDefinition
from dtos.mcp import MCPDTO
from mcp_server.tools import ToolCatalog


def test_mcp_definitions_preserve_api_metadata():
    """Verify that mcp definitions preserve api metadata.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    apis = [DOCUMENT_METADATA]
    assert apis
    for api in apis:
        definition = MCPDefinition.from_api(api)
        assert isinstance(definition, MCPDTO)
        tool = ToolCatalog._tool(definition)
        assert tool.name == api.operation_id
        assert tool.title == api.summary
        assert tool.description == api.description.text(api.user_types)
        assert tool.annotations.read_only_hint == (api.agent_access.action == AgentAction.READ)
        assert tool.annotations.destructive_hint == (api.agent_access.action == AgentAction.DELETE)
        for name in MCPDefinition.PATH_VALUE.findall(api.url):
            assert name in tool.input_schema["properties"]
            assert name in tool.input_schema["required"]
