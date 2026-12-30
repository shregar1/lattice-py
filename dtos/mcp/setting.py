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
