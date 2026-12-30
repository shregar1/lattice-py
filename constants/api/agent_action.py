"""Define the supported values for agent action.

Import AgentAction from constants.api.agent_action.

Class:
    AgentAction: Define the supported values for agent action.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.api.agent_action import AgentAction
    >>> hasattr(AgentAction, "READ")
    True
"""

from typing import Final

from constants.api.abstraction import IAPIConstant


# What an API does, as far as an agent's permissions are concerned.
class AgentAction(IAPIConstant):
    """Define the supported values for agent action.

    Attributes:
        READ (Final[str]): Named value for read.
        WRITE (Final[str]): Named value for write.
        DELETE (Final[str]): Named value for delete.
        LOGIN (Final[str]): Named value for login.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.api.agent_action import AgentAction
        >>> hasattr(AgentAction, "READ")
        True
    """

    READ: Final[str] = "READ"
    WRITE: Final[str] = "WRITE"
    DELETE: Final[str] = "DELETE"
    # Signs the user in. The MCP server calls it; an agent never gets it as a tool.
    LOGIN: Final[str] = "LOGIN"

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
        return "AgentAction"
