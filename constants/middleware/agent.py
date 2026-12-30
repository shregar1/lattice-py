"""Define the supported values for agent access.

Import AgentAccess from constants.middleware.agent.

Class:
    AgentAccess: Define the supported values for agent access.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.middleware.agent import AgentAccess
    >>> hasattr(AgentAccess, "APIS")
    True
"""

from typing import Final

from constants.api.definition import APIS as DEFINITIONS
from constants.http import HTTPHeader
from constants.middleware.abstraction import IMiddlewareConstant
from dtos.middleware.api import APIDTO


class AgentAccess(IMiddlewareConstant):
    """Define the supported values for agent access.

    Attributes:
        APIS (Final[tuple[APIDTO, ...]]): Named value for apis.
        MAX_TOOLS (Final[int]): Named value for max tools.
        HEADERS (Final[tuple[str, ...]]): Named value for headers.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.middleware.agent import AgentAccess
        >>> hasattr(AgentAccess, "APIS")
        True
    """

    APIS: Final[tuple[APIDTO, ...]] = DEFINITIONS
    # A model picks the wrong tool more often when it has more than about 30 to 50 of them.
    MAX_TOOLS: Final[int] = 50
    # Any of these makes the call an agent's, and then all three are needed.
    HEADERS: Final[tuple[str, ...]] = (
        HTTPHeader.X_AGENT,
        HTTPHeader.X_AGENT_KEY,
        HTTPHeader.X_MCP_KEY,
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
        return "AgentAccess"
