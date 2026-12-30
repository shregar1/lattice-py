"""Expose the public interface of dtos.mcp.

Import shared names from dtos.mcp and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.mcp.
    grant.py: Represent MCP grant data exchanged between layers.
    setting.py: Represent MCP setting data exchanged between layers.
    tool.py: Represent MCP data exchanged between layers.

Example:
    >>> from dtos.mcp import MCPDTO
    >>> MCPDTO is not None
    True
"""

from dtos.mcp.abstraction import IMCPDTO
from dtos.mcp.grant import MCPGrantDTO
from dtos.mcp.setting import MCPSettingDTO
from dtos.mcp.tool import MCPDTO

__all__ = ["IMCPDTO", "MCPDTO", "MCPGrantDTO", "MCPSettingDTO"]
