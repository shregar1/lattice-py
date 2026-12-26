from constants.api.agent_action import AgentAction
from constants.api.definition.metadata import DOCUMENT_METADATA
from constants.mcp_definition import MCPDefinition
from dtos.mcp import MCPDTO
from mcp_server.tools import ToolCatalog


def test_mcp_definitions_preserve_api_metadata():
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
