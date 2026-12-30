"""Represent MCP setting data exchanged between layers.

Import MCPSettingDTO from dtos.mcp.setting.

Class:
    MCPSettingDTO: Represent MCP setting data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.mcp.setting import MCPSettingDTO
    >>> from inspect import signature
    >>> 'values' in signature(MCPSettingDTO.build).parameters
    True
"""

from typing import Annotated, Self
from urllib.parse import urlsplit

from pydantic import AfterValidator, ConfigDict, Field, field_validator

from constants.layer.agent import Agent
from constants.mcp import MCP
from dtos.mcp.abstraction import IMCPDTO
from dtos.middleware.field import one_of
from utilities.hmac import DEVICE_PATTERN
from utilities.pydantic import IntegerField, SecretField, StringField, URLField


def _address(value: str) -> str:
    """Return address.

    Args:
        value (str): Value to process.

    Returns:
        str: Address result.

    Raises:
        ValueError: Must be a full http or https address. Must be only a scheme and a host. Must use https unless it is on this machine.
    """
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("must be a full http or https address")
    if parts.path.strip("/") or parts.query or parts.fragment or parts.username:
        raise ValueError("must be only a scheme and a host")
    if parts.scheme == "http" and parts.hostname not in MCP.LOOPBACK_HOSTS:
        raise ValueError("must use https unless it is on this machine")
    return value.rstrip("/")


def _backend_address(value: str) -> str:
    """Return backend address.

    Args:
        value (str): Value to process.

    Returns:
        str: Backend address result.

    Raises:
        ValueError: Must be a full http or https address.
    """
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username:
        raise ValueError("must be a full http or https address")
    return value.rstrip("/")


class MCPSettingDTO(IMCPDTO):
    """Represent MCP setting data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        agent (Annotated[str, one_of(Agent)]): Agent the server calls the backend as.
        device_fingerprint (str | None): Device identity associated with the request.
        agent_key (str): Key of that agent.
        mcp_key (str): Key of the MCP server. Not the same as the key of the agent.
        public_url (Annotated[str, AfterValidator(_address)]): Address people reach the server at. Only a scheme and a host.
        backend_url (Annotated[str, AfterValidator(_backend_address)]): Address of the backend. May be http on a private network.
        host (str): Address the server listens on.
        port (int): Port the server listens on.
        resource (str): Resource.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(**values) (Self): Build MCP setting DTO.

    Example:
        >>> from dtos.mcp.setting import MCPSettingDTO
        >>> from inspect import signature
        >>> 'values' in signature(MCPSettingDTO.build).parameters
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        json_schema_extra={"description": "Settings of the MCP server."},
    )

    agent: Annotated[str, one_of(Agent)] = StringField.output(
        description="Agent the server calls the backend as"
    )
    device_fingerprint: str | None = Field(default=None, repr=False, exclude=True, pattern=DEVICE_PATTERN)
    agent_key: str = SecretField.output(min_length=40, description="Key of that agent")
    mcp_key: str = SecretField.output(
        min_length=40, description="Key of the MCP server. Not the same as the key of the agent."
    )
    public_url: Annotated[str, AfterValidator(_address)] = URLField.output(
        description="Address people reach the server at. Only a scheme and a host."
    )
    backend_url: Annotated[str, AfterValidator(_backend_address)] = URLField.output(
        description="Address of the backend. May be http on a private network."
    )
    host: str = StringField.output(
        default=MCP.DEFAULT_HOST, description="Address the server listens on", examples=["127.0.0.1"]
    )
    port: int = IntegerField.output(
        default=MCP.DEFAULT_PORT, ge=1, le=65535, description="Port the server listens on", examples=[8000]
    )

    @field_validator("mcp_key")
    @classmethod
    def _keys_are_different(cls, value: str, info) -> str:
        """Return keys are different for MCPSettingDTO.

        Args:
            value (str): Value to process.
            info (Any): Info.

        Returns:
            str: Value returned to the caller.

        Raises:
            ValueError: The MCP server and the agent need a key of their own.
        """
        if value == info.data.get("agent_key"):
            raise ValueError("the MCP server and the agent need a key of their own")
        return value

    @property
    def resource(self) -> str:
        """Return resource for MCPSettingDTO.

        Args:
            None.

        Returns:
            str: Resource result for MCPSettingDTO.

        Raises:
            None.
        """
        return f"{self.public_url}{MCP.PATH}"

    @classmethod
    def build(cls, **values: object) -> Self:
        """Build MCP setting DTO.

        Args:
            values (object): Values.

        Returns:
            Self: Build result for MCPSettingDTO.

        Raises:
            None.
        """
        return cls(**{name: value for name, value in values.items() if value is not None})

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
        return "MCPSettingDTO"
