"""Define the common interface for dtos.agent.

Extend IAgentDTO when adding implementations to dtos.agent.

Class:
    IAgentDTO: Define the shared agent DTO contract.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.agent.abstraction import IAgentDTO
    >>> IAgentDTO.__name__
    'IAgentDTO'
"""

from dtos.abstraction import IDTO


class IAgentDTO(IDTO):
    """Define the shared agent DTO contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from dtos.agent.abstraction import IAgentDTO
        >>> IAgentDTO.__name__
        'IAgentDTO'
    """
