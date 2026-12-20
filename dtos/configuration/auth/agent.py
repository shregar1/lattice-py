from typing import Annotated, Self

from pydantic import ConfigDict, StringConstraints, model_validator

from constants.api.tag import APITag
from constants.layer.agent import Agent
from constants.layer.configuration import Configuration
from dtos.configuration.auth.abstraction import IAuthConfigurationDTO
from dtos.middleware.access import AccessDTO
from dtos.middleware.field import one_of
from utilities.pydantic import DictField, DTOField, ListField, SecretField

# Only the hash of a key is stored. Make one with: python -m scripts.agent_key
KeyHash = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


class AgentCredentialDTO(IAuthConfigurationDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        json_schema_extra={"description": "The key of one agent and what it may do."},
    )

    key_hash: KeyHash = SecretField.output(description="Hash of the key. The key itself is not stored.")
    access: AccessDTO = DTOField.output(description="What the agent may do")
    tags: frozenset[Annotated[str, one_of(APITag)]] = ListField.output(
        min_length=1, description="Business areas the agent works in. It cannot use an API of any other area."
    )

    @property
    def entity(self) -> str:
        return "AgentCredentialDTO"


class AgentConfigurationDTO(IAuthConfigurationDTO):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        json_schema_extra={"description": "The agents that may call the API."},
    )

    mcp_key_hash: KeyHash | None = SecretField.output(
        default=None, description="Hash of the key of the MCP server. Needed as soon as there is an agent."
    )
    agents: dict[Annotated[str, one_of(Agent)], AgentCredentialDTO] = DictField.output(
        default_factory=dict, description="The agents by name. One that is not listed cannot call anything."
    )

    @model_validator(mode="after")
    def _keys_are_different(self) -> Self:
        if not self.agents:
            return self
        if self.mcp_key_hash is None:
            raise ValueError("mcp_key_hash is needed as soon as there is an agent")
        hashes = [self.mcp_key_hash, *(agent.key_hash for agent in self.agents.values())]
        if len(set(hashes)) != len(hashes):
            raise ValueError("Every agent and the MCP server need a key of their own")
        return self

    @property
    def entity(self) -> str:
        return Configuration.AGENT
