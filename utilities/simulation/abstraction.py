"""Define the common interface for utilities.simulation.

Extend ISimulationUtility when adding implementations to utilities.simulation.

Class:
    ISimulationUtility: Define the shared simulation utility contract.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.simulation.abstraction import ISimulationUtility
    >>> ISimulationUtility.__name__
    'ISimulationUtility'
"""

from utilities.abstraction import IUtility


class ISimulationUtility(IUtility):
    """Define the shared simulation utility contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from utilities.simulation.abstraction import ISimulationUtility
        >>> ISimulationUtility.__name__
        'ISimulationUtility'
    """
