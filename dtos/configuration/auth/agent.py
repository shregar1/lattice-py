"""Define agent auth configuration types.

Import AgentCredentialDTO, AgentConfigurationDTO, KeyHash from dtos.configuration.auth.agent.

Class:
    AgentCredentialDTO: Represent agent credential data exchanged between layers.
    AgentConfigurationDTO: Represent agent configuration data exchanged between layers.

Method:
    None.

Var:
    KeyHash (Any): Key hash.

Example:
    >>> from dtos.configuration.auth.agent import AgentCredentialDTO
    >>> 'key_hash' in AgentCredentialDTO.model_fields
    True
"""

from typing import Annotated, Self

from pydantic import ConfigDict, StringConstraints, model_validator

from constants.api.tag import APITag
from constants.layer.agent import Agent
from constants.layer.configuration import Configuration
from dtos.configuration.auth.abstraction import IAuthConfigurationDTO
from dtos.middleware.access import AccessDTO
from dtos.middleware.field import one_of
from utilities.pydantic import DTOField, DictField, ListField, SecretField

# Only the hash of a key is stored. Make one with: python -m scripts.agent_key
KeyHash = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


class AgentCredentialDTO(IAuthConfigurationDTO):
    """Represent agent credential data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        key_hash (KeyHash): Hash of the key. The key itself is not stored.
        access (AccessDTO): What the agent may do.
        tags (frozenset[Annotated[str, one_of(APITag)]]): Business areas the agent works in. It cannot use an API of any other area.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.auth.agent import AgentCredentialDTO
        >>> 'key_hash' in AgentCredentialDTO.model_fields
        True
    """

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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "AgentCredentialDTO"


class AgentConfigurationDTO(IAuthConfigurationDTO):
    """Represent agent configuration data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        mcp_key_hash (KeyHash | None): Hash of the key of the MCP server. Needed as soon as there is an agent.
        agents (dict[Annotated[str, one_of(Agent)], AgentCredentialDTO]): The agents by name. One that is not listed cannot call anything.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.configuration.auth.agent import AgentConfigurationDTO
        >>> 'mcp_key_hash' in AgentConfigurationDTO.model_fields
        True
    """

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
        """Return keys are different for AgentConfigurationDTO.

        Args:
            None.

        Returns:
            Self: Keys are different result for AgentConfigurationDTO.

        Raises:
            ValueError: Mcp_key_hash is needed as soon as there is an agent. Every agent and the MCP server need a key of their own.
        """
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
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return Configuration.AGENT
