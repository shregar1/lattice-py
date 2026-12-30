"""Define the common interface for agents.

Extend IAgent when adding implementations to agents.

Class:
    IAgent: Define the shared agent contract.

Method:
    None.

Var:
    None.

Example:
    >>> from agents.abstraction import IAgent
    >>> IAgent.__name__
    'IAgent'
"""

from abstractions.agent import AgentLayer


class IAgent(AgentLayer):
    """Define the shared agent contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from agents.abstraction import IAgent
        >>> IAgent.__name__
        'IAgent'
    """
