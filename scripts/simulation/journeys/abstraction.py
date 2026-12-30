"""Define the common interface for scripts.simulation.journeys.

Extend IJourney when adding implementations to scripts.simulation.journeys.

Class:
    IJourney: Define the shared journey contract.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.simulation.journeys.abstraction import IJourney
    >>> callable(IJourney.cases)
    True
"""

from abc import abstractmethod

from dtos.simulation import CaseDTO
from scripts.simulation.abstraction import ISimulationScript


class IJourney(ISimulationScript):
    """Define the shared journey contract.

    Attributes:
        name (str): Name that identifies the requested item.

    Methods:
        cases() (tuple[CaseDTO, ...]): Return cases for IJourney.

    Example:
        >>> from scripts.simulation.journeys.abstraction import IJourney
        >>> callable(IJourney.cases)
        True
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Return name for IJourney.

        Args:
            None.

        Returns:
            str: Name result for IJourney.

        Raises:
            None.
        """

    @abstractmethod
    def cases(self) -> tuple[CaseDTO, ...]:
        """Return cases for IJourney.

        Args:
            None.

        Returns:
            tuple[CaseDTO, ...]: Cases result for IJourney.

        Raises:
            None.
        """
