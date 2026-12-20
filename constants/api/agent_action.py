from typing import Final

from constants.api.abstraction import IAPIConstant


# What an API does, as far as an agent's permissions are concerned.
class AgentAction(IAPIConstant):
    READ: Final[str] = "READ"
    WRITE: Final[str] = "WRITE"
    DELETE: Final[str] = "DELETE"
    # Signs the user in. The MCP server calls it; an agent never gets it as a tool.
    LOGIN: Final[str] = "LOGIN"

    @property
    def entity(self) -> str:
        return "AgentAction"
