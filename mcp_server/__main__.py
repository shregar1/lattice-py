"""Run one MCP worker against a configured API and identity provider.

Import from_environment, main from mcp_server.__main__.

Class:
    None.

Method:
    from_environment() (MCPServer): Construct the result from environment.
    main() (None): Run the main command using the supplied command-line options.

Var:
    None.

Example:
    None.
"""

import uvicorn
from pathlib import Path

from dotenv import load_dotenv

from constants.api.definition.metadata import DOCUMENT_READ_ENV
from constants.layer.utility import Utility
from constants.mcp import MCPSetting
from dependencies.dto import dto_type
from dependencies.utility import UtilityDependency
from dtos.mcp.setting import MCPSettingDTO
from mcp_server.backend import ExternalLoginBackend
from mcp_server.server import MCPServer


def from_environment() -> MCPServer:
    """Construct the result from environment.

    Args:
        None.

    Returns:
        MCPServer: From environment result.

    Raises:
        ValueError: Set exactly one of MCP_LOGIN_URL or MCP_LOGIN_PATH. MCP_LOGIN_PATH must be a path on the backend. MCP_LOGIN_URL must include its origin. DOCUMENT READ ENV must be true or false.
    """
    env = UtilityDependency(Utility.ENV).resolve()
    setting = dto_type(MCPSettingDTO).build(
        agent=env.require(MCPSetting.AGENT),
        device_fingerprint=env.get("LATTICE_DEVICE_FINGERPRINT"),
        agent_key=env.require(MCPSetting.AGENT_KEY),
        mcp_key=env.require(MCPSetting.MCP_KEY),
        public_url=env.require(MCPSetting.PUBLIC_URL),
        backend_url=env.require(MCPSetting.BACKEND_URL),
        host=env.get(MCPSetting.HOST),
        port=env.get_int(MCPSetting.PORT),
    )
    login = env.get("MCP_LOGIN_URL")
    path = env.get("MCP_LOGIN_PATH")
    if bool(login) == bool(path):
        raise ValueError("Set exactly one of MCP_LOGIN_URL or MCP_LOGIN_PATH")
    if path and (not path.startswith("/") or path.startswith("//")):
        raise ValueError("MCP_LOGIN_PATH must be a path on the backend")
    if login and login.startswith("/"):
        raise ValueError("MCP_LOGIN_URL must include its origin")
    document_read = env.get(DOCUMENT_READ_ENV, "false").lower()
    if document_read not in ("true", "false"):
        raise ValueError(f"{DOCUMENT_READ_ENV} must be true or false")
    return MCPServer(
        setting,
        ExternalLoginBackend(setting, login or path),
        document_read=document_read == "true",
    )


def main() -> None:
    """Run the main command using the supplied command-line options.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    load_dotenv(Path.cwd() / ".env")
    server = from_environment()
    uvicorn.run(
        server.build(),
        host=server.setting.host,
        port=server.setting.port,
        proxy_headers=False,
        access_log=False,
    )


if __name__ == "__main__":
    main()
