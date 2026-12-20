from abc import ABC, abstractmethod

from dtos.simulation import CaseDTO


class IJourney(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def cases(self) -> tuple[CaseDTO, ...]:
        pass
