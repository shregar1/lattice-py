"""Represent agent access data exchanged between layers.

Import AgentAccessDTO from dtos.middleware.agent.

Class:
    AgentAccessDTO: Represent agent access data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.agent import AgentAccessDTO
    >>> 'action' in AgentAccessDTO.model_fields
    True
"""

from typing import Annotated, Self

from pydantic import ConfigDict, model_validator

from constants.api.agent_action import AgentAction
from constants.layer.agent import Agent
from dtos.middleware.abstraction import IMiddlewareDTO
from dtos.middleware.field import one_of
from utilities.pydantic import ListField, StringField


class AgentAccessDTO(IMiddlewareDTO):
    """Represent agent access data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        action (Annotated[str, one_of(AgentAction)] | None): What an agent must be allowed to do to use the API. Null: no agent may use it.
        blocked (frozenset[Annotated[str, one_of(Agent)]]): Agents that may not use it, even though others may.
        is_tool (bool): Whether this operation is exposed as an agent tool.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from dtos.middleware.agent import AgentAccessDTO
        >>> 'action' in AgentAccessDTO.model_fields
        True
    """

    model_config = ConfigDict(
        extra="forbid", frozen=True, json_schema_extra={"description": "Which agents may use an API."}
    )

    action: Annotated[str, one_of(AgentAction)] | None = StringField.output(
        description="What an agent must be allowed to do to use the API. Null: no agent may use it."
    )
    blocked: frozenset[Annotated[str, one_of(Agent)]] = ListField.output(
        default=frozenset(), description="Agents that may not use it, even though others may"
    )

    @model_validator(mode="after")
    def _blocks_only_when_allowed(self) -> Self:
        """Return blocks only when allowed for AgentAccessDTO.

        Args:
            None.

        Returns:
            Self: Self returned to the caller.

        Raises:
            ValueError: No agent may use this API, so there is none to block.
        """
        if self.blocked and self.action is None:
            raise ValueError("No agent may use this API, so there is none to block")
        return self

    @property
    def is_tool(self) -> bool:
        """Check whether is tool.

        Args:
            None.

        Returns:
            bool: Whether the tool condition holds.

        Raises:
            None.
        """
        return self.action is not None and self.action != AgentAction.LOGIN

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
        return "AgentAccessDTO"
