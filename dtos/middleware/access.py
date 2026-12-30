"""Represent access data exchanged between layers.

Import AccessDTO from dtos.middleware.access.

Class:
    AccessDTO: Represent access data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.middleware.access import AccessDTO
    >>> from inspect import signature
    >>> 'action' in signature(AccessDTO.can).parameters
    True
"""

from pydantic import ConfigDict

from constants.api.agent_action import AgentAction
from dtos.middleware.abstraction import IMiddlewareDTO
from utilities.pydantic import BooleanField


class AccessDTO(IMiddlewareDTO):
    """Represent access data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        read (bool): Whether it may read.
        write (bool): Whether it may create and change.
        delete (bool): Whether it may delete.
        entity (str): Name used to identify the component within its layer.

    Methods:
        can(action) (bool): Return can for AccessDTO.

    Example:
        >>> from dtos.middleware.access import AccessDTO
        >>> from inspect import signature
        >>> 'action' in signature(AccessDTO.can).parameters
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={
            "description": "What one agent may do. Everything has to be stated, so nothing is allowed by accident."
        },
    )

    read: bool = BooleanField.output(description="Whether it may read")
    write: bool = BooleanField.output(description="Whether it may create and change")
    delete: bool = BooleanField.output(description="Whether it may delete")

    def can(self, action: str) -> bool:
        """Return can for AccessDTO.

        Args:
            action (str): Action.

        Returns:
            bool: Whether the can check succeeds.

        Raises:
            None.
        """
        return {
            AgentAction.READ: self.read,
            AgentAction.WRITE: self.write,
            AgentAction.DELETE: self.delete,
        }.get(action, False)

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
        return "AccessDTO"
