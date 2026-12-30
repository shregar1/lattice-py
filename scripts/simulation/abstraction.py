"""Define the common interface for scripts.simulation.

Extend ISimulationScript when adding implementations to scripts.simulation.

Class:
    ISimulationScript: Define the shared simulation script contract.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.simulation.abstraction import ISimulationScript
    >>> ISimulationScript.__name__
    'ISimulationScript'
"""

from scripts.abstraction import IScript


class ISimulationScript(IScript):
    """Define the shared simulation script contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from scripts.simulation.abstraction import ISimulationScript
        >>> ISimulationScript.__name__
        'ISimulationScript'
    """
