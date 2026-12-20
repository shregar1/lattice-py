from pydantic import ConfigDict, Field

from dtos.mcp.abstraction import IMCPDTO


# What a person's sign-in gives the MCP server. It is only ever stored encrypted.
class MCPGrantDTO(IMCPDTO):
    model_config = ConfigDict(extra="ignore", frozen=True)

    access_token: str = Field(min_length=1, repr=False)
    user_urn: str
    user_type: str
    expires_at: int

    @property
    def entity(self) -> str:
        return "MCPGrantDTO"
