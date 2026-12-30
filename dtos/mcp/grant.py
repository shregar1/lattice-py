"""Represent MCP grant data exchanged between layers.

Import MCPGrantDTO from dtos.mcp.grant.

Class:
    MCPGrantDTO: Represent MCP grant data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.mcp.grant import MCPGrantDTO
    >>> 'access_token' in MCPGrantDTO.model_fields
    True
"""

from pydantic import ConfigDict

from dtos.mcp.abstraction import IMCPDTO
from utilities.pydantic import IntegerField, SecretField, StringField


class MCPGrantDTO(IMCPDTO):
    """Represent MCP grant data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        access_token (str): Token for the backend.
        user_urn (str): The person.
        user_type (str): Type of user the person is.
        expires_at (int): When the token stops working, in seconds since 1970.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.mcp.grant import MCPGrantDTO
        >>> 'access_token' in MCPGrantDTO.model_fields
        True
    """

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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "MCPGrantDTO"
