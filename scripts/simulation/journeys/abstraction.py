from abc import abstractmethod

from dtos.simulation import CaseDTO
from scripts.simulation.abstraction import ISimulationScript


class IJourney(ISimulationScript):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def cases(self) -> tuple[CaseDTO, ...]:
        pass
