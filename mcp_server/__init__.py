"""Expose the public interface of mcp_server.

Import shared names from mcp_server and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    __main__.py: Run one MCP worker against a configured API and identity provider.
    abstraction.py: Define the common interface for mcp_server.
    auth.py: Define auth mcp server types.
    backend.py: Define backend mcp server types.
    codes.py: Define codes mcp server types.
    seal.py: Define seal for seal.
    server.py: Define MCP server for server.
    sign_in.py: Define sign in page for sign in.
    tools.py: Define tools mcp server types.

Example:
    >>> from mcp_server import IMCPServer
    >>> IMCPServer is not None
    True
"""

from mcp_server.abstraction import IMCPServer

__all__ = ["IMCPServer"]
