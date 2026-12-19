from abc import ABC, abstractmethod

from abstractions.abstraction import ILayer


class UtilityLayer(ILayer, ABC):
    @property
    @abstractmethod
    def entity(self) -> str:
        pass
