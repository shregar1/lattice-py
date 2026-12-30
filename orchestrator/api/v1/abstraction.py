"""Define the common interface for orchestrator.api.v1.

Extend IV1Orchestrator when adding implementations to orchestrator.api.v1.

Class:
    IV1Orchestrator: Define the shared V1 orchestrator contract.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.api.v1.abstraction import IV1Orchestrator
    >>> IV1Orchestrator.__name__
    'IV1Orchestrator'
"""

from orchestrator.api.abstraction import IAPIOrchestrator


class IV1Orchestrator(IAPIOrchestrator):
    """Define the shared V1 orchestrator contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from orchestrator.api.v1.abstraction import IV1Orchestrator
        >>> IV1Orchestrator.__name__
        'IV1Orchestrator'
    """
