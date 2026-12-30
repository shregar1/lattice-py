"""Provide common behavior for the agent layer.

Import AgentLayer from abstractions.agent.

Class:
    AgentLayer: Provide common behavior for the agent layer.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.agent import AgentLayer
    >>> from inspect import signature
    >>> 'request' in signature(AgentLayer.run).parameters
    True
"""

from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer
from abstractions.dto import DTOLayer


class AgentLayer(ILayer, ABC):
    """Provide common behavior for the agent layer.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        run(request) (DTOLayer): Run the agent layer operation.

    Example:
        >>> from abstractions.agent import AgentLayer
        >>> from inspect import signature
        >>> 'request' in signature(AgentLayer.run).parameters
        True
    """

    @abstractmethod
    async def run(self, request: DTOLayer) -> DTOLayer:
        """Run the agent layer operation.

        Args:
            request (DTOLayer): Incoming request and its scoped state.

        Returns:
            DTOLayer: Outcome of the agent layer operation.

        Raises:
            None.
        """

    @property
    @abstractmethod
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
