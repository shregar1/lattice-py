from abc import ABC, abstractmethod


class ConstantLayer(ABC):
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
