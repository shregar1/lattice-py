"""Define the common interface for orchestrator.

Extend IOrchestrator when adding implementations to orchestrator.

Class:
    IOrchestrator: Define the shared orchestrator contract.

Method:
    None.

Var:
    None.

Example:
    >>> from orchestrator.abstraction import IOrchestrator
    >>> IOrchestrator.__name__
    'IOrchestrator'
"""

from abstractions.orchestrator import OrchestratorLayer


class IOrchestrator(OrchestratorLayer):
    """Define the shared orchestrator contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from orchestrator.abstraction import IOrchestrator
        >>> IOrchestrator.__name__
        'IOrchestrator'
    """
