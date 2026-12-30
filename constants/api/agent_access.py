"""Define the supported values for API agent access.

Import APIAgentAccess from constants.api.agent_access.

Class:
    APIAgentAccess: Define the supported values for API agent access.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.agent_access import APIAgentAccess
    >>> hasattr(APIAgentAccess, "READ")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant
from constants.api.agent_action import AgentAction
from dependencies.dto import dto_type
from dtos.middleware.agent import AgentAccessDTO


class APIAgentAccess(IAPIConstant):
    """Define the supported values for API agent access.

    Attributes:
        READ (Final[AgentAccessDTO]): Named value for read.
        WRITE (Final[AgentAccessDTO]): Named value for write.
        DELETE (Final[AgentAccessDTO]): Named value for delete.
        LOGIN (Final[AgentAccessDTO]): Named value for login.
        NOT_ALLOWED (Final[AgentAccessDTO]): Named value for not allowed.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.agent_access import APIAgentAccess
        >>> hasattr(APIAgentAccess, "READ")
        True
    """

    READ: Final[AgentAccessDTO] = dto_type(AgentAccessDTO)(action=AgentAction.READ)
    WRITE: Final[AgentAccessDTO] = dto_type(AgentAccessDTO)(action=AgentAction.WRITE)
    DELETE: Final[AgentAccessDTO] = dto_type(AgentAccessDTO)(action=AgentAction.DELETE)
    LOGIN: Final[AgentAccessDTO] = dto_type(AgentAccessDTO)(action=AgentAction.LOGIN)
    NOT_ALLOWED: Final[AgentAccessDTO] = dto_type(AgentAccessDTO)(action=None)
    # To keep one agent away from an API that others may use:
    # dto_type(AgentAccessDTO)(action=AgentAction.WRITE, blocked=[Agent.NAME])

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
        return "APIAgentAccess"
