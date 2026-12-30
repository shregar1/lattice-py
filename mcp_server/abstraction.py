"""Define the common interface for mcp_server.

Extend IMCPServer when adding implementations to mcp_server.

Class:
    IMCPServer: Define the shared MCP server contract.

Method:
    None.

Var:
    None.

Example:
    >>> from mcp_server.abstraction import IMCPServer
    >>> IMCPServer.__name__
    'IMCPServer'
"""

from abstractions.mcp_server import MCPServerLayer


class IMCPServer(MCPServerLayer):
    """Define the shared MCP server contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from mcp_server.abstraction import IMCPServer
        >>> IMCPServer.__name__
        'IMCPServer'
    """
