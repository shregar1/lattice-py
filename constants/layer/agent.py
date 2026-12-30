"""Define the supported values for agent.

Import Agent from constants.layer.agent.

Class:
    Agent: Define the supported values for agent.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.agent import Agent
    >>> hasattr(Agent, "DOCUMENT_READER")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Agent(ILayerConstant):
    """Define the supported values for agent.

    Attributes:
        DOCUMENT_READER (Final[str]): Named value for document reader.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.agent import Agent
        >>> hasattr(Agent, "DOCUMENT_READER")
        True
    """

    DOCUMENT_READER: Final[str] = "DOCUMENT_READER"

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
        return type(self).__name__
