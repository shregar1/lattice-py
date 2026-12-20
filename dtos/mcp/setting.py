from typing import Annotated, Self
from urllib.parse import urlsplit

from pydantic import AfterValidator, ConfigDict, Field, field_validator

from constants.layer.agent import Agent
from constants.mcp import MCP
from dtos.mcp.abstraction import IMCPDTO
from dtos.middleware.field import one_of


def _address(value: str) -> str:
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("must be a full http or https address")
    if parts.path.strip("/") or parts.query or parts.fragment or parts.username:
        raise ValueError("must be only a scheme and a host")
    if parts.scheme == "http" and parts.hostname not in MCP.LOOPBACK_HOSTS:
        raise ValueError("must use https unless it is on this machine")
    return value.rstrip("/")


def _backend_address(value: str) -> str:
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username:
        raise ValueError("must be a full http or https address")
    return value.rstrip("/")


class MCPSettingDTO(IMCPDTO):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    agent: Annotated[str, one_of(Agent)]
    agent_key: str = Field(min_length=40, repr=False)
    mcp_key: str = Field(min_length=40, repr=False)
    public_url: Annotated[str, AfterValidator(_address)]
    # May be http on a private network.
    backend_url: Annotated[str, AfterValidator(_backend_address)]
    host: str = MCP.DEFAULT_HOST
    port: int = Field(default=MCP.DEFAULT_PORT, ge=1, le=65535)

    @field_validator("mcp_key")
    @classmethod
    def _keys_are_different(cls, value: str, info) -> str:
        if value == info.data.get("agent_key"):
            raise ValueError("the MCP server and the agent need a key of their own")
        return value

    @property
    def resource(self) -> str:
        return f"{self.public_url}{MCP.PATH}"

    @classmethod
    def build(cls, **values: object) -> Self:
        return cls(**{name: value for name, value in values.items() if value is not None})

    @property
    def entity(self) -> str:
        return "MCPSettingDTO"
