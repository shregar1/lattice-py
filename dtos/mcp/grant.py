from pydantic import ConfigDict

from dtos.mcp.abstraction import IMCPDTO
from utilities.pydantic import IntegerField, SecretField, StringField


class MCPGrantDTO(IMCPDTO):
    model_config = ConfigDict(
        extra="ignore",
        frozen=True,
        json_schema_extra={
            "description": "What the sign-in of a person gives the MCP server. It is only ever stored encrypted."
        },
    )

    access_token: str = SecretField.output(min_length=1, description="Token for the backend")
    user_urn: str = StringField.output(description="The person")
    user_type: str = StringField.output(description="Type of user the person is")
    expires_at: int = IntegerField.output(
        description="When the token stops working, in seconds since 1970", examples=[1767225600]
    )

    @property
    def entity(self) -> str:
        return "MCPGrantDTO"
