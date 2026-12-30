from abc import abstractmethod

from abstractions.abstraction import ILayer


class ConstantLayer(ILayer):
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
