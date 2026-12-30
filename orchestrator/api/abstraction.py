"""Define the common interface for orchestrator.api.

Extend IAPIOrchestrator when adding implementations to orchestrator.api.

Class:
    IAPIOrchestrator: Define the shared API orchestrator contract.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.api.abstraction import IAPIOrchestrator
    >>> IAPIOrchestrator.__name__
    'IAPIOrchestrator'
"""

from orchestrator.abstraction import IOrchestrator


class IAPIOrchestrator(IOrchestrator):
    """Define the shared API orchestrator contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from orchestrator.api.abstraction import IAPIOrchestrator
        >>> IAPIOrchestrator.__name__
        'IAPIOrchestrator'
    """
