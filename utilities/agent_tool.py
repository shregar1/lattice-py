"""Provide reusable agent tool operations.

Import AgentToolUtility from utilities.agent_tool.

Class:
    AgentToolUtility: Provide reusable agent tool operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.agent_tool import AgentToolUtility
    >>> from inspect import signature
    >>> 'agent' in signature(AgentToolUtility.tools).parameters
    True
"""

from collections.abc import Collection, Sequence
from typing import Any

from configurations.auth.agent import AgentConfiguration
from constants.middleware.agent import AgentAccess
from dtos.middleware.api import APIDTO
from utilities.abstraction import IUtility


class AgentToolUtility(IUtility):
    """Provide reusable agent tool operations.

    Attributes:
        agents (Any): Agents.
        entity (str): Name used to identify the component within its layer.

    Methods:
        tools(agent, user_type, tags=None, apis=...) (list[APIDTO]): Return tools for AgentToolUtility.
        can_use(api, agent) (bool): Check whether can use.

    Example:
        >>> from utilities.agent_tool import AgentToolUtility
        >>> from inspect import signature
        >>> 'agent' in signature(AgentToolUtility.tools).parameters
        True
    """

    def __init__(
        self,
        *args: Any,
        agent_configuration: AgentConfiguration | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize AgentToolUtility with args, agent_configuration, kwargs.

        Args:
            args (Any): Additional positional arguments.
            agent_configuration (AgentConfiguration | None): Agent configuration.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.agents = (agent_configuration or AgentConfiguration.get_instance()).config.agents

    def tools(
        self,
        agent: str,
        user_type: str,
        tags: Collection[str] | None = None,
        apis: Sequence[APIDTO] = AgentAccess.APIS,
    ) -> list[APIDTO]:
        """Return tools for AgentToolUtility.

        Args:
            agent (str): Agent.
            user_type (str): User type.
            tags (Collection[str] | None): Tags.
            apis (Sequence[APIDTO]): Apis.

        Returns:
            list[APIDTO]: Tools result for AgentToolUtility.

        Raises:
            None.
        """
        return [
            api
            for api in apis
            if (tags is None or not set(tags).isdisjoint(api.tags))
            and user_type in api.user_types
            and self.can_use(
                api=api,
                agent=agent,
            )
        ]

    def can_use(self, api: APIDTO, agent: str) -> bool:
        """Check whether can use.

        Args:
            api (APIDTO): Api.
            agent (str): Agent.

        Returns:
            bool: Whether the use condition holds.

        Raises:
            None.
        """
        credential = self.agents.get(agent)
        return (
            credential is not None
            and api.agent_access.is_tool
            and agent not in api.agent_access.blocked
            and credential.access.can(api.agent_access.action)
            and not credential.tags.isdisjoint(api.tags)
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
        return "AgentToolUtility"
